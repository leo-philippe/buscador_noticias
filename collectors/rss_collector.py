import feedparser
import re
import time
import unicodedata
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config import RSS_FEEDS, MAX_ARTICLES_PER_FEED, MAX_AGE_HOURS, MAX_AGE_PER_SOURCE

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"}

# Padrões de data em URLs: /2026/07/26/, 2026-07-26, 20260726
_URL_DATE_PATTERNS = [
    re.compile(r"/(\d{4})/(\d{2})/(\d{2})/"),   # /YYYY/MM/DD/
    re.compile(r"[/-](\d{4})-(\d{2})-(\d{2})"),  # YYYY-MM-DD
    re.compile(r"/(\d{4})(\d{2})(\d{2})[/_-]"),  # YYYYMMDD
]


def _strip_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    # Remove "Leia mais" e timestamps como "(07/26/2026 - 15h31)"
    text = re.sub(r"Leia mais\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\(\d{2}/\d{2}/\d{4}\s*-\s*\d+h\d+\)", "", text)
    # Colapsa espaços múltiplos e quebras de linha
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _extract_real_url(url: str) -> str:
    """Folha usa redir.folha.com.br/.../*https://real-url — extrai a URL real."""
    match = re.search(r"\*+(https?://\S+)", url)
    return match.group(1) if match else url


def _parse_date_from_struct(entry) -> Optional[datetime]:
    for attr in ("published_parsed", "updated_parsed"):
        val = getattr(entry, attr, None)
        if val:
            try:
                return datetime(*val[:6])
            except Exception:
                pass
    return None


def _parse_date_from_url(url: str) -> Optional[datetime]:
    for pattern in _URL_DATE_PATTERNS:
        m = pattern.search(url)
        if m:
            try:
                return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except Exception:
                pass
    return None


def _parse_date(entry) -> Optional[datetime]:
    """Tenta RSS struct primeiro; se falhar, extrai da URL do link."""
    date = _parse_date_from_struct(entry)
    if date:
        return date
    link = entry.get("link", "")
    if link:
        return _parse_date_from_url(link)
    return None


def _make_article(entry, source: str) -> Dict:
    raw_link = entry.get("link", "")
    link = _extract_real_url(raw_link)
    resumo = _strip_html(entry.get("summary", ""))[:700]
    return {
        "titulo":       _strip_html(entry.get("title", "")).strip(),
        "link":         link,
        "fonte":        source,
        "data":         _parse_date(entry),
        "resumo":       resumo,
        "tema_enem":    None,
        "score_ml":     0.0,
        "score_trends": 0,
        "score_final":  0.0,
    }


def collect_rss(console=None) -> List[Dict]:
    articles = []
    for source, url in RSS_FEEDS.items():
        max_age = MAX_AGE_PER_SOURCE.get(source, MAX_AGE_HOURS)
        cutoff = datetime.now() - timedelta(hours=max_age)
        try:
            feed = feedparser.parse(url, request_headers=HEADERS)
            entries = feed.entries[:MAX_ARTICLES_PER_FEED]
            count = 0
            skipped_date = 0
            skipped_old = 0
            for entry in entries:
                titulo = _strip_html(entry.get("title", "")).strip()
                link = entry.get("link", "")
                if not titulo or not link:
                    continue
                article = _make_article(entry, source)
                if article["data"] is None:
                    skipped_date += 1
                    continue
                if article["data"] < cutoff:
                    skipped_old += 1
                    continue
                articles.append(article)
                count += 1

            if console:
                detail = ""
                if skipped_date:
                    detail += f" | {skipped_date} sem data"
                if skipped_old:
                    detail += f" | {skipped_old} antigos"
                console.print(f"  [dim]{source}: {count} artigos{detail}[/]")
            time.sleep(0.3)
        except Exception as e:
            if console:
                console.print(f"  [yellow]! {source}: {e}[/]")
    return articles
