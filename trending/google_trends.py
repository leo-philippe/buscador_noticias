import json
import time
import warnings
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from config import TEMA_TRENDS_QUERY, TRENDS_GEO, TRENDS_TIMEFRAME, ML_WEIGHT, TRENDS_WEIGHT

warnings.filterwarnings("ignore", category=FutureWarning, module="pytrends")

_CACHE_FILE = Path("noticias/trends_cache.json")


def _load_cache() -> Dict[str, int]:
    if _CACHE_FILE.exists():
        try:
            data = json.loads(_CACHE_FILE.read_text(encoding="utf-8"))
            if data.get("date") == datetime.now().strftime("%Y-%m-%d"):
                return data.get("scores", {})
        except Exception:
            pass
    return {}


def _save_cache(scores: Dict[str, int]) -> None:
    _CACHE_FILE.parent.mkdir(exist_ok=True)
    data = {"date": datetime.now().strftime("%Y-%m-%d"), "scores": scores}
    _CACHE_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _fetch_from_google(console=None) -> Dict[str, int]:
    try:
        from pytrends.request import TrendReq
    except ImportError:
        if console:
            console.print("  [yellow]! pytrends não instalado — Trends score = 0[/]")
        return {}

    try:
        pytrends = TrendReq(hl="pt-BR", tz=180, timeout=(10, 30))
    except Exception as e:
        if console:
            console.print(f"  [yellow]! Falha ao inicializar pytrends: {e}[/]")
        return {}

    scores: Dict[str, int] = {}
    themes = list(TEMA_TRENDS_QUERY.items())

    for i in range(0, len(themes), 5):
        batch = themes[i: i + 5]
        terms = [term for _, term in batch]
        try:
            pytrends.build_payload(terms, timeframe=TRENDS_TIMEFRAME, geo=TRENDS_GEO)
            df = pytrends.interest_over_time()
            if df is not None and not df.empty:
                df = df.drop(columns=["isPartial"], errors="ignore")
                for name, term in batch:
                    if term in df.columns:
                        series = df[term].replace(False, 0)
                        try:
                            scores[name] = int(series.max())
                        except (TypeError, ValueError):
                            scores[name] = 0
                    else:
                        scores[name] = 0
            else:
                for name, _ in batch:
                    scores[name] = 0
            time.sleep(20)
        except Exception as e:
            if console:
                console.print(f"  [yellow]! Trends batch {i // 5 + 1}: {type(e).__name__}: {e}[/]")
            for name, _ in batch:
                scores[name] = 0
            time.sleep(5)

    return scores


def get_trends(console=None) -> Dict[str, int]:
    """
    Fase 1 — busca os scores de tendência para os 23 temas ANTES da coleta.
    Retorna dict {tema: score 0-100}. Usa cache diário se disponível.
    Se o Google bloquear (429), retorna dict com zeros e rankeia só pelo ML.
    """
    cached = _load_cache()
    if cached:
        if console:
            console.print("  [dim]Cache do dia encontrado — pulando consulta ao Google[/]")
        return cached

    if console:
        console.print("  [dim]Consultando Google Trends para os 23 temas...[/]")

    trends = _fetch_from_google(console)

    if trends and any(v > 0 for v in trends.values()):
        _save_cache(trends)
        if console:
            console.print("  [dim]Scores salvos em cache para o dia[/]")
    else:
        if console:
            console.print("  [yellow]  Trends indisponível (429 ou sem dados) — ranking só por ML hoje[/]")

    return trends


def apply_scores(articles: List[Dict], trends: Dict[str, int], console=None) -> List[Dict]:
    """
    Fase 5 — aplica os scores de Trends já obtidos na Fase 1 a cada artigo.
    Se trends estiver vazio, score_final = score_ml (ML com peso total).
    """
    trends_disponivel = bool(trends and any(v > 0 for v in trends.values()))

    ml_w  = ML_WEIGHT     if trends_disponivel else 1.0
    tr_w  = TRENDS_WEIGHT if trends_disponivel else 0.0

    for article in articles:
        tema = article.get("tema_enem") or ""
        article["score_trends"] = trends.get(tema, 0)
        ml_norm = article.get("score_ml", 0.0) / 100.0
        tr_norm = article["score_trends"] / 100.0
        article["score_final"] = round((ml_norm * ml_w + tr_norm * tr_w) * 100, 1)

    if console and not trends_disponivel:
        console.print("  [dim]Score final calculado usando somente ML (Trends indisponível)[/]")

    return articles


# Mantém compatibilidade com código legado
def score_articles(articles: List[Dict], console=None) -> List[Dict]:
    trends = get_trends(console)
    return apply_scores(articles, trends, console)
