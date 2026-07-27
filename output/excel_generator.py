from pathlib import Path
from datetime import datetime
from typing import List, Dict

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, GradientFill
from openpyxl.utils import get_column_letter
from openpyxl.styles.numbers import FORMAT_NUMBER_00

HEADERS = ["Data", "Título", "Fonte", "Link", "Tema ENEM", "Score ML (%)", "Trends (0-100)", "Score Final", "Resumo"]

COL_WIDTHS = [18, 58, 18, 13, 32, 14, 15, 14, 85]

# ── Color palette ─────────────────────────────────────────────────────────────
HEADER_FILL   = PatternFill("solid", fgColor="0C1525")   # navy brand
HEADER_FONT   = Font(bold=True, color="FFFFFF", size=11, name="Calibri")
ACCENT_FILL   = PatternFill("solid", fgColor="F5A623")   # amber (score final header)
ACCENT_FONT   = Font(bold=True, color="0C1525", size=11, name="Calibri")

ROW_FILL_A    = PatternFill("solid", fgColor="F0F4FF")   # light blue-ish
ROW_FILL_B    = PatternFill("solid", fgColor="FFFFFF")

THIN  = Side(style="thin",   color="D0D8E8")
THICK = Side(style="medium", color="0C1525")
BORDER      = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BORDER_TOP  = Border(left=THIN, right=THIN, top=THICK, bottom=THIN)

# Score Final colors
SCORE_HIGH   = PatternFill("solid", fgColor="C6EFCE")   # green ≥ 65
SCORE_MED    = PatternFill("solid", fgColor="FFEB9C")   # yellow 35-64
SCORE_LOW    = PatternFill("solid", fgColor="FFC7CE")   # red < 35

# Per-theme pastel colors for the Tema ENEM column
TEMA_FILL: Dict[str, PatternFill] = {
    "Tecnologia e Sociedade":               PatternFill("solid", fgColor="BDD7EE"),
    "Meio Ambiente / Clima":                PatternFill("solid", fgColor="C6EFCE"),
    "Questão Racial":                       PatternFill("solid", fgColor="FFEB9C"),
    "Direitos das Mulheres":                PatternFill("solid", fgColor="FFC7CE"),
    "Saúde Mental":                         PatternFill("solid", fgColor="E2CFFF"),
    "Saúde Pública / SUS":                  PatternFill("solid", fgColor="C6EFCE"),
    "Educação":                             PatternFill("solid", fgColor="FFE4B5"),
    "Democracia / Cidadania":               PatternFill("solid", fgColor="BDD7EE"),
    "Desigualdade Social":                  PatternFill("solid", fgColor="FFD9B3"),
    "Trabalho / Economia":                  PatternFill("solid", fgColor="E8E8E8"),
    "Violência / Segurança Pública":        PatternFill("solid", fgColor="FFC7CE"),
    "Pessoas com Deficiência":              PatternFill("solid", fgColor="B3E5FC"),
    "Povos Indígenas":                      PatternFill("solid", fgColor="D4EDDA"),
    "Fake News / Desinformação":            PatternFill("solid", fgColor="FFD9B3"),
    "Migração / Refugiados":                PatternFill("solid", fgColor="CCE5FF"),
    "Privacidade de Dados":                 PatternFill("solid", fgColor="E2CFFF"),
    "Alimentação":                          PatternFill("solid", fgColor="D4EDDA"),
    "Idosos":                               PatternFill("solid", fgColor="FFF3CD"),
    "Mobilidade Urbana / Moradia":          PatternFill("solid", fgColor="CCE5FF"),
    "Exclusão Digital":                     PatternFill("solid", fgColor="FFD0DC"),
    "Cultura e Identidade Brasileira":      PatternFill("solid", fgColor="FFF3CD"),
    "Direitos da Criança e do Adolescente": PatternFill("solid", fgColor="D4EDDA"),
    "População LGBTQIA+":                   PatternFill("solid", fgColor="FFD0DC"),
    "Fora do Escopo":                       PatternFill("solid", fgColor="F8F8F8"),
}


def _score_fill(score: float) -> PatternFill:
    if score >= 65:
        return SCORE_HIGH
    if score >= 35:
        return SCORE_MED
    return SCORE_LOW


def _rank_badge(rank: int) -> str:
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    return medals.get(rank, f"#{rank:02d}")


def _write_sheet(ws, articles: List[Dict], only_relevant: bool) -> None:
    # Header row
    for col, header in enumerate(HEADERS, 1):
        cell = ws.cell(row=1, column=col, value=header)
        if col == 8:  # Score Final — amber accent
            cell.fill = ACCENT_FILL
            cell.font = ACCENT_FONT
        else:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=False)
        cell.border = BORDER

    ws.row_dimensions[1].height = 26
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(HEADERS))}1"

    rank = 0
    row  = 2
    for article in articles:
        tema = article.get("tema_enem") or ""
        if only_relevant and tema in ("Fora do Escopo", "Erro", ""):
            continue

        rank += 1
        data = article.get("data")
        data_str = data.strftime("%d/%m/%Y %H:%M") if isinstance(data, datetime) else ""
        score_final = float(article.get("score_final") or 0)

        resumo = article.get("resumo", "") or ""
        titulo = article.get("titulo", "")
        if only_relevant and rank <= 5:
            titulo = f"{_rank_badge(rank)} {titulo}"

        values = [
            data_str,
            titulo,
            article.get("fonte", ""),
            article.get("link", ""),
            tema,
            article.get("score_ml", 0),
            article.get("score_trends", 0),
            score_final,
            resumo[:700],
        ]

        alt_fill = ROW_FILL_A if row % 2 == 0 else ROW_FILL_B
        row_font = Font(name="Calibri", size=10)

        for col, value in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=value)
            cell.alignment = Alignment(wrap_text=(col in (2, 9)), vertical="top")
            cell.border = BORDER
            cell.fill = alt_fill
            cell.font = row_font

        # Clickable hyperlink (col 4)
        link_val = article.get("link", "")
        if link_val:
            link_cell = ws.cell(row=row, column=4)
            link_cell.hyperlink = link_val
            link_cell.value = "↗ abrir"
            link_cell.font = Font(name="Calibri", size=10, color="1565C0", underline="single")

        # Tema ENEM — pastel color per theme (col 5)
        tema_cell = ws.cell(row=row, column=5)
        tema_fill = TEMA_FILL.get(tema, alt_fill)
        tema_cell.fill = tema_fill
        tema_cell.font = Font(name="Calibri", size=10, bold=True)
        tema_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        # Score Final — color + bold (col 8)
        score_cell = ws.cell(row=row, column=8)
        score_cell.fill  = _score_fill(score_final)
        score_cell.font  = Font(name="Calibri", size=10, bold=True)
        score_cell.alignment = Alignment(horizontal="center", vertical="center")
        score_cell.number_format = "0.0"

        # Score ML — center (col 6)
        ws.cell(row=row, column=6).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=row, column=6).number_format = "0.0"

        # Trends — center (col 7)
        ws.cell(row=row, column=7).alignment = Alignment(horizontal="center", vertical="center")

        row += 1

    # Column widths
    for col, width in enumerate(COL_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(col)].width = width

    # Tab color
    ws.sheet_properties.tabColor = "0C1525"


def _deduplicate(articles: List[Dict]) -> List[Dict]:
    seen_urls, seen_titles, unique = set(), set(), []
    for a in articles:
        url   = a.get("link", "").split("?")[0].rstrip("/")
        title = a.get("titulo", "").strip().lower()[:60]
        if url and url in seen_urls:
            continue
        if title and title in seen_titles:
            continue
        seen_urls.add(url)
        seen_titles.add(title)
        unique.append(a)
    return unique


def generate(articles: List[Dict]) -> str:
    deduped = _deduplicate(articles)
    sorted_articles = sorted(deduped, key=lambda a: a.get("score_final", 0), reverse=True)

    wb = openpyxl.Workbook()

    ws_rel = wb.active
    ws_rel.title = "Relevantes"
    _write_sheet(ws_rel, sorted_articles, only_relevant=True)

    ws_all = wb.create_sheet("Todas")
    _write_sheet(ws_all, sorted_articles, only_relevant=False)

    output_dir = Path("noticias")
    output_dir.mkdir(exist_ok=True)
    # Um único arquivo por dia — sobrescreve a cada execução
    filepath = output_dir / f"noticias_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
    wb.save(filepath)
    return str(filepath)
