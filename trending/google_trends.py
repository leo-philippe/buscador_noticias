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


def _fetch_trends_scores(console=None) -> Dict[str, int]:  # noqa: C901
    """
    Returns a dict mapping each ENEM theme to its Google Trends score (0-100).
    Queries in batches of 5 to respect pytrends limits.
    Falls back to 0 for any theme that fails.
    """
    try:
        from pytrends.request import TrendReq
    except ImportError:
        if console:
            console.print("  [yellow]! pytrends não instalado — Trends score = 0[/]")
        return {}

    # Minimal TrendReq — avoid unsupported params in some versions
    try:
        pytrends = TrendReq(hl="pt-BR", tz=180, timeout=(10, 30))
    except Exception as e:
        if console:
            console.print(f"  [yellow]! Falha ao inicializar pytrends: {e}[/]")
        return {}

    scores: Dict[str, int] = {}
    themes = list(TEMA_TRENDS_QUERY.items())

    for i in range(0, len(themes), 5):
        batch = themes[i : i + 5]
        terms = [term for _, term in batch]

        try:
            pytrends.build_payload(terms, timeframe=TRENDS_TIMEFRAME, geo=TRENDS_GEO)
            df = pytrends.interest_over_time()

            if df is not None and not df.empty:
                df = df.drop(columns=["isPartial"], errors="ignore")
                for name, term in batch:
                    if term in df.columns:
                        # Replace False (from pytrends fillna) with 0, then take max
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

            time.sleep(20)  # Evitar 429 — Google limita requisições consecutivas

        except Exception as e:
            if console:
                console.print(f"  [yellow]! Trends batch {i//5 + 1}: {type(e).__name__}: {e}[/]")
            for name, _ in batch:
                scores[name] = 0
            time.sleep(5)

    return scores


def score_articles(articles: List[Dict], console=None) -> List[Dict]:
    cached = _load_cache()
    if cached:
        if console:
            console.print("  [dim]Cache do dia encontrado — pulando consulta ao Google[/]")
        trends = cached
    else:
        trends = _fetch_trends_scores(console)
        if trends and any(v > 0 for v in trends.values()):
            _save_cache(trends)
            if console:
                console.print("  [dim]Scores salvos em cache para o dia[/]")
        elif not trends or all(v == 0 for v in trends.values()):
            if console:
                console.print("  [yellow]Trends indisponível hoje — sem cache (tentará amanhã)[/]")

    if not trends:
        if console:
            console.print("  [yellow]Google Trends indisponível — scores definidos como 0[/]")

    for article in articles:
        tema = article.get("tema_enem") or ""
        article["score_trends"] = trends.get(tema, 0)

        ml_norm = article.get("score_ml", 0.0) / 100.0
        tr_norm = article.get("score_trends", 0) / 100.0
        article["score_final"] = round((ml_norm * ML_WEIGHT + tr_norm * TRENDS_WEIGHT) * 100, 1)

    return articles
