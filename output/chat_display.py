from datetime import datetime
from typing import List, Dict
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.rule import Rule
from config import TOP_N

console = Console()


def _score_color(score: float) -> str:
    if score >= 70:
        return "green"
    if score >= 40:
        return "yellow"
    return "red"


def _medal(rank: int) -> str:
    return {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank:02d}")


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


def display_top(articles: List[Dict]) -> None:
    # Todos os artigos classificados, sem excluir "Fora do Escopo"
    classified = [a for a in articles if a.get("tema_enem") not in (None, "Erro", "")]
    classified = _deduplicate(classified)
    top = sorted(classified, key=lambda a: a.get("score_final", 0), reverse=True)[:TOP_N]

    today = datetime.now().strftime("%d/%m/%Y")
    console.print()
    console.print(Rule(f"[bold blue] TOP {TOP_N} NOTÍCIAS DO DIA — {today} [/]"))
    console.print()

    if not top:
        console.print("[yellow]Nenhuma notícia encontrada hoje.[/]")
        return

    for rank, article in enumerate(top, 1):
        score_final = float(article.get("score_final") or 0)
        score_ml    = float(article.get("score_ml") or 0)
        score_tr    = int(article.get("score_trends") or 0)
        tema        = article.get("tema_enem", "")
        titulo      = article.get("titulo", "")
        fonte       = article.get("fonte", "")
        link        = article.get("link", "")
        color       = _score_color(score_final)

        body = Text()
        body.append(f"{titulo}\n", style="bold white")
        body.append(f"  📰 {fonte}", style="dim white")
        body.append("   🏷  ", style="dim")
        body.append(f"{tema}\n", style="cyan")
        body.append(f"  ML: ", style="dim")
        body.append(f"{score_ml:.0f}%", style="white")
        body.append("   Trends: ", style="dim")
        body.append(f"{score_tr}/100", style="white")
        body.append("   Score final: ", style="dim")
        body.append(f"{score_final:.0f}", style=f"bold {color}")
        body.append(f"\n  🔗 {link}", style="blue")

        console.print(Panel(
            body,
            title=f"[bold]{_medal(rank)}[/]",
            border_style=color,
            padding=(0, 1),
        ))

    console.print()


# Mantém compatibilidade com import antigo
display_top10 = display_top
