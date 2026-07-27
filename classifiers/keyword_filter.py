import unicodedata
import re
from typing import List, Dict, Tuple
from config import KEYWORDS_BLOCKLIST, ENGLISH_BLOCKLIST, ENGLISH_SOURCES


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower())
    return re.sub(r"[̀-ͯ]", "", text)


_BLOCKLIST    = [_normalize(kw) for kw in KEYWORDS_BLOCKLIST]
_EN_BLOCKLIST = [kw.lower() for kw in ENGLISH_BLOCKLIST]


def keyword_filter(articles: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    """
    Aplica somente a blocklist (esportes, entretenimento, mercado financeiro).
    Todos os demais artigos seguem para o NLI — que é mais preciso que keywords.
    Retorna (relevantes, descartados).
    """
    relevant, discarded = [], []

    for article in articles:
        text_raw  = f"{article['titulo']} {article['resumo']}".lower()
        text_norm = _normalize(text_raw)

        if article["fonte"] in ENGLISH_SOURCES:
            if any(bl in text_raw for bl in _EN_BLOCKLIST):
                discarded.append(article)
            else:
                relevant.append(article)
        else:
            if any(bl in text_norm for bl in _BLOCKLIST):
                discarded.append(article)
            else:
                relevant.append(article)

    return relevant, discarded
