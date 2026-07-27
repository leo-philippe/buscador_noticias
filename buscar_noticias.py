"""
buscar-noticia — Agregador de notícias para os 23 temas do ENEM

Uso:
    py buscar_noticias.py

Saídas:
    - noticias/noticias_YYYY-MM-DD.xlsx  (aba Relevantes + aba Todas)
    - Top 5 do dia exibido no terminal

Fluxo:
    Fase 1   → Google Trends (busca antes da coleta — falha cedo, rankeia só por ML)
    Fase 2   → Coleta de notícias (RSS + Guardian API + Nexo)
    Fase 3   → Blocklist (descarta esportes, entretenimento, mercado financeiro)
    Fase 4   → Classificação NLI em 23 temas (todos os artigos não-bloqueados)
    Fase 4.5 → Enriquecimento: busca o artigo completo dos melhores fallbacks e tenta reclassificar
    Fase 5   → Aplica scores de Trends aos artigos classificados
    Fase 6   → Gera Excel diário
    Fase 7   → Exibe Top 5 no terminal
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

    # ── Fase 1: Google Trends ─────────────────────────────────────────────────
    console.print("[bold]Fase 1[/] Consultando Google Trends (BR)...")

    from trending.google_trends import get_trends, apply_scores
    trends = get_trends(console)

    tem_trends = bool(trends and any(v > 0 for v in trends.values()))
    top_tema   = max(trends, key=trends.get) if tem_trends else None
    if tem_trends and top_tema:
        console.print(f"  [dim]Tema mais buscado hoje: [cyan]{top_tema}[/] ({trends[top_tema]}/100)[/]")
    console.print(f"[green]✓[/] Trends {'obtidos' if tem_trends else 'indisponíveis — ranking só por ML'}\n")

    # ── Fase 2: Coleta ────────────────────────────────────────────────────────
    console.print("[bold]Fase 2[/] Coletando notícias das fontes...")

    from collectors.rss_collector import collect_rss
    from collectors.guardian_api  import collect_guardian
    from collectors.nexo_sitemap  import collect_nexo

    articles = []
    articles += collect_rss(console)
    articles += collect_guardian(console)
    articles += collect_nexo(console)

    console.print(f"[green]✓[/] {len(articles)} artigos coletados\n")

    # ── Fase 3: Blocklist ─────────────────────────────────────────────────────
    console.print("[bold]Fase 3[/] Blocklist (esportes / entretenimento / mercado)...")

    from classifiers.keyword_filter import keyword_filter
    relevant, discarded = keyword_filter(articles)

    console.print(f"[green]✓[/] {len(relevant)} artigos seguem para NLI | {len(discarded)} bloqueados\n")

    if not relevant:
        console.print("[red]Nenhum artigo passou a blocklist — encerrando.[/]")
        sys.exit(0)

    # ── Fase 4: Classificação NLI ─────────────────────────────────────────────
    console.print("[bold]Fase 4[/] Classificação ML zero-shot (NLI) em 23 temas...")
    console.print("[dim]  Na primeira execução, o modelo (~278 MB) será baixado agora.[/]\n")

    from classifiers.nli_classifier import classify, enrich_fallbacks
    classified = classify(relevant, console)

    in_scope = [a for a in classified if a.get("tema_enem") not in ("Fora do Escopo", "Erro", None, "")]
    console.print(f"\n[green]✓[/] {len(in_scope)} artigos classificados nos temas ENEM "
                  f"| {len(classified) - len(in_scope)} fora do escopo\n")

    # ── Fase 4.5: Enriquecimento dos melhores fallbacks ───────────────────────
    console.print("[bold]Fase 4.5[/] Buscando conteúdo completo dos melhores fallbacks...")

    classified = enrich_fallbacks(classified, console, top_n=10)

    in_scope_after = [a for a in classified if a.get("tema_enem") not in ("Fora do Escopo", "Erro", None, "")]
    novos = len(in_scope_after) - len(in_scope)
    if novos > 0:
        console.print(f"[green]✓[/] +{novos} artigos reclassificados → total {len(in_scope_after)} no escopo ENEM\n")
    else:
        console.print(f"[green]✓[/] Nenhum novo artigo reclassificado\n")

    all_articles = classified + discarded

    # ── Fase 5: Aplica Trends ─────────────────────────────────────────────────
    console.print("[bold]Fase 5[/] Aplicando scores de Trends aos artigos...")

    all_articles = apply_scores(all_articles, trends, console)

    console.print("[green]✓[/] Score final calculado\n")

    # ── Fase 6: Excel ─────────────────────────────────────────────────────────
    console.print("[bold]Fase 6[/] Gerando arquivo Excel...")

    from output.excel_generator import generate
    excel_path = generate(all_articles)

    console.print(f"[green]✓[/] Salvo em [bold]{excel_path}[/]\n")

    # ── Fase 7: Top 5 ─────────────────────────────────────────────────────────
    console.print("[bold]Fase 7[/] Top 5 do dia")

    from output.chat_display import display_top
    display_top(all_articles)

    elapsed = round(time.time() - start)
    mins, secs = divmod(elapsed, 60)
    console.print(f"[dim]Tempo total: {mins}m {secs}s[/]\n")


if __name__ == "__main__":
    main()
