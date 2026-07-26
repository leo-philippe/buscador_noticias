"""
buscar-noticia — Agregador de notícias para os 20 temas do ENEM

Uso:
    python buscar_noticias.py

Saídas:
    - noticias/noticias_YYYY-MM-DD_HH-MM.xlsx  (aba Relevantes + aba Todas)
    - Top 5 do dia exibido no terminal

Primeira execução: o modelo NLI (~278 MB) é baixado automaticamente via HuggingFace.
"""

import sys
import time
from rich.console import Console
from rich.rule import Rule

console = Console()


def main() -> None:
    start = time.time()

    console.print()
    console.print(Rule("[bold blue]buscar-noticia[/] — Agregador ENEM"))
    console.print()

    # ── Fase 1: Coleta ────────────────────────────────────────────────────────
    console.print("[bold]Fase 1[/] Coletando notícias das fontes...")

    from collectors.rss_collector  import collect_rss
    from collectors.guardian_api   import collect_guardian
    from collectors.nexo_sitemap   import collect_nexo

    articles = []
    articles += collect_rss(console)
    articles += collect_guardian(console)
    articles += collect_nexo(console)

    console.print(f"[green]✓[/] {len(articles)} artigos coletados no total\n")

    # ── Fase 2: Pré-filtro ────────────────────────────────────────────────────
    console.print("[bold]Fase 2[/] Filtro por keywords dos 20 temas...")

    from classifiers.keyword_filter import keyword_filter
    relevant, discarded = keyword_filter(articles)

    console.print(f"[green]✓[/] {len(relevant)} artigos passaram | {len(discarded)} descartados\n")

    if not relevant:
        console.print("[red]Nenhum artigo passou o filtro — encerrando.[/]")
        sys.exit(0)

    # ── Fase 3: Classificação NLI ─────────────────────────────────────────────
    console.print("[bold]Fase 3[/] Classificação ML zero-shot (NLI)...")
    console.print("[dim]  Na primeira execução, o modelo (~278 MB) será baixado agora.[/]\n")

    from classifiers.nli_classifier import classify
    classified = classify(relevant, console)

    in_scope = [a for a in classified if a.get("tema_enem") not in ("Fora do Escopo", "Erro")]
    console.print(f"\n[green]✓[/] {len(in_scope)} artigos classificados nos temas ENEM\n")

    # Reattach discarded articles (with empty ML scores) for the "Todas" tab
    all_articles = classified + discarded

    # ── Fase 4: Google Trends ─────────────────────────────────────────────────
    console.print("[bold]Fase 4[/] Consultando Google Trends (BR)...")

    from trending.google_trends import score_articles
    all_articles = score_articles(all_articles, console)

    console.print("[green]✓[/] Scores de tendência calculados\n")

    # ── Fase 5: Excel ─────────────────────────────────────────────────────────
    console.print("[bold]Fase 5[/] Gerando arquivo Excel...")

    from output.excel_generator import generate
    excel_path = generate(all_articles)

    console.print(f"[green]✓[/] Salvo em [bold]{excel_path}[/]\n")

    # ── Fase 6: Top 10 no chat ────────────────────────────────────────────────
    console.print("[bold]Fase 6[/] Exibindo Top 5 do dia")

    from output.chat_display import display_top10
    display_top10(all_articles)

    elapsed = round(time.time() - start)
    mins, secs = divmod(elapsed, 60)
    console.print(f"[dim]Tempo total: {mins}m {secs}s[/]\n")


if __name__ == "__main__":
    main()
