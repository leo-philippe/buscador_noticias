"""
Gera um PNG estilizado com as notícias do Top 5 + melhores do dia.
Uso: py output/render_screenshot.py
Saída: noticias/tabela_YYYY-MM-DD.png
"""

import glob
import os
import sys
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    import openpyxl
except ImportError as e:
    print(f"Erro: {e}. Instale com: pip install Pillow openpyxl")
    sys.exit(1)


# ── Dimensões ────────────────────────────────────────────────────────────────
IMG_W     = 1280
PAD_X     = 38
PAD_Y     = 38
ROW_H     = 46
HEADER_H  = 52
TITLE_H   = 64
FOOTER_H  = 42
MAX_ROWS  = 12

# ── Colunas a exibir (índice 0-based no Excel: Data=0, Título=1, Fonte=2, Tema=4, Score=7)
COLS      = [0, 1, 2, 4, 7]
COL_NAMES = ["Data", "Título", "Fonte", "Tema ENEM", "Score"]
COL_W     = [105, 470, 140, 225, 80]    # soma = 1020

# ── Paleta ────────────────────────────────────────────────────────────────────
C_NAVY    = (12,  21,  37)
C_AMBER   = (245, 166, 35)
C_WHITE   = (255, 255, 255)
C_LGRAY   = (240, 244, 255)
C_DTEXT   = (30,  40,  60)
C_MUTED   = (100, 115, 140)
C_BORDER  = (200, 210, 230)
C_TITLE   = (12,  21,  37)

SCORE_HIGH = (198, 239, 206)
SCORE_MED  = (255, 235, 156)
SCORE_LOW  = (255, 199, 206)

TEMA_BG = {
    "Tecnologia e Sociedade":               (189, 215, 238),
    "Meio Ambiente / Clima":                (198, 239, 206),
    "Questão Racial":                       (255, 235, 156),
    "Direitos das Mulheres":                (255, 199, 206),
    "Saúde Mental":                         (226, 207, 255),
    "Saúde Pública / SUS":                  (198, 239, 218),
    "Educação":                             (255, 228, 181),
    "Democracia / Cidadania":               (189, 215, 238),
    "Desigualdade Social":                  (255, 217, 179),
    "Trabalho / Economia":                  (220, 220, 220),
    "Violência / Segurança Pública":        (255, 199, 206),
    "Pessoas com Deficiência":              (179, 229, 252),
    "Povos Indígenas":                      (200, 237, 210),
    "Fake News / Desinformação":            (255, 217, 179),
    "Migração / Refugiados":                (204, 229, 255),
    "Privacidade de Dados":                 (226, 207, 255),
    "Alimentação":                          (200, 237, 210),
    "Idosos":                               (255, 243, 205),
    "Mobilidade Urbana / Moradia":          (204, 229, 255),
    "Exclusão Digital":                     (255, 208, 220),
    "Cultura e Identidade Brasileira":      (255, 243, 189),
    "Direitos da Criança e do Adolescente": (200, 237, 210),
    "População LGBTQIA+":                   (255, 208, 220),
}
TEMA_DEFAULT_BG = (242, 242, 242)

MEDAL_COLORS = {1: (212, 175, 55), 2: (168, 168, 168), 3: (176, 116, 64)}
MEDAL_DEFAULT = (12, 21, 37)

# Prefixes added by excel_generator — strip before display
_MEDAL_PREFIXES = ("🥇 ", "🥈 ", "🥉 ", "#01 ", "#02 ", "#03 ", "#04 ", "#05 ",
                   "#06 ", "#07 ", "#08 ", "#09 ", "#10 ", "#11 ", "#12 ")


def _strip_badge(title: str) -> str:
    for p in _MEDAL_PREFIXES:
        if title.startswith(p):
            return title[len(p):]
    return title


def _find_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = []
    if bold:
        candidates = [
            "C:/Windows/Fonts/calibrib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
        ]
    else:
        candidates = [
            "C:/Windows/Fonts/calibri.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _score_color(score):
    try:
        v = float(score)
    except (TypeError, ValueError):
        return SCORE_LOW
    if v >= 65:
        return SCORE_HIGH
    if v >= 35:
        return SCORE_MED
    return SCORE_LOW


def _truncate(text: str, font, max_px: int) -> str:
    if not text:
        return ""
    while len(text) > 1:
        bbox = font.getbbox(text + "…")
        if bbox[2] - bbox[0] <= max_px:
            return text + "…" if len(text) < len(text) else text
        text = text[:-1]
    return text


def _trunc(text: str, font, max_px: int) -> str:
    """Truncate text to fit within max_px width."""
    text = str(text or "")
    if not text:
        return ""
    if font.getlength(text) <= max_px:
        return text
    while text and font.getlength(text + "…") > max_px:
        text = text[:-1]
    return text + "…"


def _load_data():
    files = sorted(glob.glob("noticias/noticias_*.xlsx"), reverse=True)
    if not files:
        print("Nenhum arquivo Excel encontrado em noticias/")
        sys.exit(1)

    wb   = openpyxl.load_workbook(files[0])
    file_date = Path(files[0]).stem.replace("noticias_", "")

    # Prefer "Relevantes" tab
    ws = wb["Relevantes"] if "Relevantes" in wb.sheetnames else wb.active
    rows = list(ws.iter_rows(values_only=True))

    headers = [str(h or "") for h in rows[0]]
    data    = []
    for r in rows[1:MAX_ROWS + 1]:
        row_dict = {headers[i]: r[i] for i in range(min(len(headers), len(r)))}
        if row_dict.get("Título"):
            data.append(row_dict)

    return data, file_date


def generate_image(output_path: str | None = None) -> str:
    data, file_date = _load_data()

    n_rows  = min(len(data), MAX_ROWS)
    img_h   = PAD_Y + TITLE_H + HEADER_H + n_rows * ROW_H + FOOTER_H + PAD_Y

    img  = Image.new("RGB", (IMG_W, img_h), C_WHITE)
    draw = ImageDraw.Draw(img)

    # ── Fonts ─────────────────────────────────────────────────────────────────
    f_title   = _find_font(22, bold=True)
    f_sub     = _find_font(12, bold=False)
    f_header  = _find_font(11, bold=True)
    f_data    = _find_font(11, bold=False)
    f_score   = _find_font(12, bold=True)
    f_tema    = _find_font(10, bold=True)
    f_badge   = _find_font(13, bold=True)

    # ── Title bar ────────────────────────────────────────────────────────────
    draw.rectangle([0, 0, IMG_W, TITLE_H], fill=C_NAVY)
    # Amber left rail
    draw.rectangle([0, 0, 5, TITLE_H], fill=C_AMBER)
    title_txt = "ENEM — Top Notícias do Dia"
    draw.text((PAD_X + 10, TITLE_H // 2 - 14), title_txt, font=f_title, fill=C_WHITE)
    date_txt  = f"Atualizado em {file_date}"
    draw.text((IMG_W - PAD_X - f_sub.getlength(date_txt), TITLE_H // 2 - 8),
              date_txt, font=f_sub, fill=C_AMBER)

    y = TITLE_H

    # ── Table x positions ─────────────────────────────────────────────────────
    x_starts = [PAD_X]
    for w in COL_W[:-1]:
        x_starts.append(x_starts[-1] + w)
    total_w = sum(COL_W)

    # ── Column headers ────────────────────────────────────────────────────────
    draw.rectangle([PAD_X, y, PAD_X + total_w, y + HEADER_H], fill=C_NAVY)
    for i, (name, xs, cw) in enumerate(zip(COL_NAMES, x_starts, COL_W)):
        # Amber accent on "Score" header
        fill = C_AMBER if name == "Score" else C_NAVY
        draw.rectangle([xs, y, xs + cw, y + HEADER_H], fill=fill)
        text_color = C_NAVY if name == "Score" else C_WHITE
        tx = xs + (cw - f_header.getlength(name)) // 2
        ty = y + (HEADER_H - 14) // 2
        draw.text((tx, ty), name, font=f_header, fill=text_color)

    # Horizontal border under header
    draw.line([PAD_X, y + HEADER_H, PAD_X + total_w, y + HEADER_H],
              fill=C_AMBER, width=2)
    y += HEADER_H

    # ── Data rows ─────────────────────────────────────────────────────────────
    for idx, row in enumerate(data[:n_rows]):
        rank       = idx + 1
        bg         = C_LGRAY if idx % 2 == 0 else C_WHITE
        titulo_raw = str(row.get("Título", "") or "")
        fonte      = str(row.get("Fonte",  "") or "")
        tema       = str(row.get("Tema ENEM", "") or "")
        score_v    = row.get("Score Final", 0)
        data_v     = str(row.get("Data", "") or "")[:10]

        tema_color = TEMA_BG.get(tema, TEMA_DEFAULT_BG)
        score_col  = _score_color(score_v)

        # Row background
        draw.rectangle([PAD_X, y, PAD_X + total_w, y + ROW_H], fill=bg)

        # Column backgrounds (tema + score override)
        tema_xi = x_starts[3]
        draw.rectangle([tema_xi, y, tema_xi + COL_W[3], y + ROW_H], fill=tema_color)

        score_xi = x_starts[4]
        draw.rectangle([score_xi, y, score_xi + COL_W[4], y + ROW_H], fill=score_col)

        # ── Data ──────────────────────────────────────────────────────────────
        cy = y + (ROW_H - 13) // 2  # vertical center

        # Data (col 0)
        draw.text((x_starts[0] + 4, cy), _trunc(data_v, f_data, COL_W[0] - 8),
                  font=f_data, fill=C_MUTED)

        # Título with rank badge (col 1) — draw pill shape, no emoji dependency
        badge_txt   = str(rank)
        badge_color = MEDAL_COLORS.get(rank, MEDAL_DEFAULT)
        pill_w, pill_h = 24, 18
        pill_x = x_starts[1] + 4
        pill_y = cy - 1
        draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h],
                                radius=4, fill=badge_color)
        bw = int(f_tema.getlength(badge_txt))
        draw.text((pill_x + (pill_w - bw) // 2, pill_y + 3), badge_txt,
                  font=f_tema, fill=C_WHITE)
        titulo_clean = _strip_badge(titulo_raw)
        titulo_trunc = _trunc(titulo_clean, f_data, COL_W[1] - pill_w - 16)
        draw.text((pill_x + pill_w + 6, cy), titulo_trunc, font=f_data, fill=C_DTEXT)

        # Fonte (col 2)
        draw.text((x_starts[2] + 4, cy), _trunc(fonte, f_data, COL_W[2] - 8),
                  font=f_data, fill=C_DTEXT)

        # Tema (col 3) — centered
        tema_trunc = _trunc(tema, f_tema, COL_W[3] - 8)
        tx = tema_xi + (COL_W[3] - f_tema.getlength(tema_trunc)) // 2
        draw.text((tx, cy), tema_trunc, font=f_tema, fill=C_DTEXT)

        # Score (col 4) — centered, bold
        score_txt = f"{float(score_v or 0):.0f}"
        tx = score_xi + (COL_W[4] - f_score.getlength(score_txt)) // 2
        draw.text((tx, cy - 1), score_txt, font=f_score, fill=C_DTEXT)

        # Row separator
        draw.line([PAD_X, y + ROW_H, PAD_X + total_w, y + ROW_H],
                  fill=C_BORDER, width=1)
        y += ROW_H

    # ── Outer border ──────────────────────────────────────────────────────────
    draw.rectangle([PAD_X, TITLE_H, PAD_X + total_w, y],
                   outline=C_NAVY, width=2)

    # ── Footer ────────────────────────────────────────────────────────────────
    footer_txt = "github.com/leo-philippe/buscador_noticias  ·  ML: mDeBERTa zero-shot · Google Trends BR"
    fw = f_sub.getlength(footer_txt)
    draw.text(((IMG_W - fw) // 2, y + 12), footer_txt, font=f_sub, fill=C_MUTED)

    # ── Save ──────────────────────────────────────────────────────────────────
    if not output_path:
        Path("noticias").mkdir(exist_ok=True)
        output_path = f"noticias/tabela_{file_date}.png"

    img.save(output_path, dpi=(150, 150))
    print(f"Imagem salva em: {output_path}")
    return output_path


if __name__ == "__main__":
    path = generate_image()
    # Try to open automatically
    try:
        os.startfile(path)
    except Exception:
        pass
