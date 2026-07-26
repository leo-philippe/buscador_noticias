import re
import requests
from datetime import datetime
from typing import List, Dict

# Try story-sitemap first; fall back to sitemap_index entries
SITEMAP_URLS = [
    "https://www.nexojornal.com.br/story-sitemap.xml",
    "https://www.nexojornal.com.br/story-sitemap1.xml",
]
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def _slug_to_title(url: str) -> str:
    slug = url.rstrip("/").split("/")[-1]
    return slug.replace("-", " ").title()


def _parse_sitemap_text(text: str) -> List[Dict]:
    """Regex-based parser — tolerates malformed XML."""
    articles = []
    locs    = re.findall(r"<loc>(https://www\.nexojornal\.com\.br/[^<]+)</loc>", text)
    mods    = re.findall(r"<lastmod>([^<]+)</lastmod>", text)

    for i, loc in enumerate(locs[:30]):
        lastmod = mods[i] if i < len(mods) else ""
        try:
            data = datetime.fromisoformat(lastmod[:10])
        except Exception:
            data = datetime.now()

        articles.append({
            "titulo":       _slug_to_title(loc),
            "link":         loc,
            "fonte":        "Nexo Jornal",
            "data":         data,
            "resumo":       "",
            "tema_enem":    None,
            "score_ml":     0.0,
            "score_trends": 0,
            "score_final":  0.0,
        })
    return articles


def collect_nexo(console=None) -> List[Dict]:
    for url in SITEMAP_URLS:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            articles = _parse_sitemap_text(resp.text)
            if articles:
                if console:
                    console.print(f"  [dim]Nexo Jornal: {len(articles)} artigos (via sitemap)[/]")
                return articles
        except Exception as e:
            if console:
                console.print(f"  [yellow]! Nexo ({url.split('/')[-1]}): {e}[/]")

    if console:
        console.print("  [yellow]! Nexo Jornal: sitemap indisponível[/]")
    return []
