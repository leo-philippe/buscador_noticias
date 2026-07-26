import unicodedata
import re
from typing import List, Dict, Tuple
from config import TEMAS_ENEM, KEYWORDS_BLOCKLIST, ENGLISH_BLOCKLIST, ENGLISH_SOURCES


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower())
    return re.sub(r"[̀-ͯ]", "", text)


# Pre-compute normalized keyword sets once at import time
_ALL_THEME_KEYWORDS = [_normalize(kw) for kws in TEMAS_ENEM.values() for kw in kws]
_BLOCKLIST = [_normalize(kw) for kw in KEYWORDS_BLOCKLIST]
_EN_BLOCKLIST = [kw.lower() for kw in ENGLISH_BLOCKLIST]


def _text(article: Dict) -> str:
    return _normalize(f"{article['titulo']} {article['resumo']}")


def keyword_filter(articles: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    """
    Returns (relevant, discarded).
    English-source articles bypass the PT keyword check but still pass through
    an English blocklist (sports, entertainment, finance).
    """
    relevant, discarded = [], []

    for article in articles:
        text_raw = f"{article['titulo']} {article['resumo']}".lower()
        text_norm = _text(article)

        if article["fonte"] in ENGLISH_SOURCES:
            # Apply English blocklist before sending to NLI
            if any(bl in text_raw for bl in _EN_BLOCKLIST):
                discarded.append(article)
            else:
                relevant.append(article)
            continue

        if any(bl in text_norm for bl in _BLOCKLIST):
            discarded.append(article)
            continue

        if any(kw in text_norm for kw in _ALL_THEME_KEYWORDS):
            relevant.append(article)
        else:
            discarded.append(article)

    return relevant, discarded
