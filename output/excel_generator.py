from pathlib import Path
from datetime import datetime
from typing import List, Dict

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

HEADERS = ["Data", "Título", "Fonte", "Link", "Tema ENEM", "Score ML (%)", "Trends (0-100)", "Score Final", "Resumo"]

# Column widths matching header order
COL_WIDTHS = [18, 55, 18, 12, 30, 14, 15, 13, 80]

HEADER_FILL = PatternFill("solid", fgColor="1A237E")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)

ROW_FILL_A = PatternFill("solid", fgColor="F5F5F5")
ROW_FILL_B = PatternFill("solid", fgColor="FFFFFF")

THIN = Side(style="thin", color="CCCCCC")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def _score_fill(score: float) -> PatternFill:
    if score >= 70:
        return PatternFill("solid", fgColor="C8E6C9")   # light green
    if score >= 40:
        return PatternFill("solid", fgColor="FFF9C4")   # light yellow
    return PatternFill("solid", fgColor="FFCDD2")       # light red


def _write_sheet(ws, articles: List[Dict], only_relevant: bool) -> None:
    # Header row
    for col, header in enumerate(HEADERS, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = BORDER

    ws.row_dimensions[1].height = 22
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(HEADERS))}1"

    row = 2
    for article in articles:
        tema = article.get("tema_enem") or ""
        if only_relevant and tema in ("Fora do Escopo", "Erro", ""):
            continue

        data = article.get("data")
        data_str = data.strftime("%d/%m/%Y %H:%M") if isinstance(data, datetime) else ""
        score_final = float(article.get("score_final") or 0)

        resumo = article.get("resumo", "") or ""
        values = [
            data_str,
            article.get("titulo", ""),
            article.get("fonte", ""),
            article.get("link", ""),
            tema,
            article.get("score_ml", 0),
            article.get("score_trends", 0),
            score_final,
            resumo[:700],
        ]

        alt_fill = ROW_FILL_A if row % 2 == 0 else ROW_FILL_B

        for col, value in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=value)
            cell.alignment = Alignment(wrap_text=(col in (2, 9)), vertical="top")
            cell.border = BORDER
            cell.fill = alt_fill

        # Clickable hyperlink in "Link" column (col 4)
        link_val = article.get("link", "")
        if link_val:
            link_cell = ws.cell(row=row, column=4)
            link_cell.hyperlink = link_val
            link_cell.value = "Abrir artigo"
            link_cell.font = Font(color="1565C0", underline="single")

        # Colour the Score Final cell (col 8)
        score_cell = ws.cell(row=row, column=8)
        score_cell.fill = _score_fill(score_final)
        score_cell.font = Font(bold=True)

        row += 1

    # Column widths
    for col, width in enumerate(COL_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(col)].width = width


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
