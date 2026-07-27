import json
import re
import requests
from bs4 import BeautifulSoup

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
}

_ARTICLE_SELECTORS = [
    "article",
    {"name": "div", "class_": re.compile(r"\barticle[-_]?body\b|\bcontent[-_]?body\b|\bpost[-_]?body\b", re.I)},
    {"name": "div", "class_": re.compile(r"\barticle\b|\bstory\b|\bcontent\b", re.I)},
    "main",
]


def _extract_jsonld(soup: BeautifulSoup, max_chars: int) -> str:
    """
    Tenta extrair articleBody de JSON-LD (schema.org).
    Sites como Estadão, Folha e G1 embutem o texto completo nesse formato.
    """
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
            items = data if isinstance(data, list) else [data]
            for item in items:
                body = item.get("articleBody", "") if isinstance(item, dict) else ""
                if len(body) > 200:
                    text = re.sub(r"\s+", " ", body).strip()
                    return text[:max_chars]
        except Exception:
            continue
    return ""


def fetch_article_text(url: str, max_chars: int = 1500) -> str:
    """
    Busca o conteúdo de uma URL e retorna o texto extraído.
    Tenta dois métodos em ordem:
      1. JSON-LD (schema.org) — funciona em sites com CMS baseado em React (Estadão, Folha)
      2. Parsing HTML dos <p> — para sites com HTML estático (Agência Brasil, BBC, G1)
    Retorna string vazia em caso de falha, paywall ou timeout.
    """
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=8, allow_redirects=True)
        if resp.status_code != 200:
            return ""

        soup = BeautifulSoup(resp.text, "lxml")

        # Método 1: JSON-LD (mais confiável para sites React/Next.js)
        text = _extract_jsonld(soup, max_chars)
        if text:
            return text

        # Método 2: parsing de <p> no corpo do HTML
        for tag in soup(["script", "style", "nav", "header", "footer", "aside", "form"]):
            tag.decompose()

        def _extract_paras(node) -> str:
            paras = [
                p.get_text(" ", strip=True)
                for p in node.find_all("p")
                if len(p.get_text(strip=True)) > 40
            ]
            return re.sub(r"\s+", " ", " ".join(paras)).strip()

        # Tenta cada seletor; se o container tem pouco texto, cai para o próximo
        for sel in _ARTICLE_SELECTORS:
            body = soup.find(sel) if isinstance(sel, str) else soup.find(**sel)
            if body:
                candidate = _extract_paras(body)
                if len(candidate) >= 200:
                    return candidate[:max_chars]

        # Fallback: todos os <p> restantes no documento inteiro
        candidate = _extract_paras(soup)
        return candidate[:max_chars]

    except Exception:
        return ""
