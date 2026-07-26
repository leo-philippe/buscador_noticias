import requests
from datetime import datetime, timezone
from typing import List, Dict
from config import GUARDIAN_API_KEY, MAX_ARTICLES_PER_FEED


def collect_guardian(console=None) -> List[Dict]:
    articles = []
    try:
        resp = requests.get(
            "https://content.guardianapis.com/search",
            params={
                "api-key":      GUARDIAN_API_KEY,
                "show-fields":  "headline,trailText",
                "page-size":    min(MAX_ARTICLES_PER_FEED, 50),
                "order-by":     "newest",
            },
            timeout=15,
        )
        resp.raise_for_status()
        results = resp.json().get("response", {}).get("results", [])

        for item in results:
            fields = item.get("fields", {})
            titulo = fields.get("headline") or item.get("webTitle", "")
            resumo = fields.get("trailText", "")[:500]
            link = item.get("webUrl", "")

            pub_raw = item.get("webPublicationDate", "")
            try:
                data = datetime.fromisoformat(pub_raw.replace("Z", "+00:00")).replace(tzinfo=None)
            except Exception:
                data = datetime.now()

            articles.append({
                "titulo":       titulo.strip(),
                "link":         link,
                "fonte":        "The Guardian",
                "data":         data,
                "resumo":       resumo,
                "tema_enem":    None,
                "score_ml":     0.0,
                "score_trends": 0,
                "score_final":  0.0,
            })

        if console:
            console.print(f"  [dim]The Guardian: {len(articles)} artigos[/]")
    except Exception as e:
        if console:
            console.print(f"  [yellow]! The Guardian: {e}[/]")
    return articles
