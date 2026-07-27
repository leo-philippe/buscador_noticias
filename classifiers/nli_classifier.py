import unicodedata
import re
from typing import List, Dict
from config import (
    NLI_MODEL, NLI_THRESHOLD, NLI_VALIDATION_THRESHOLD,
    TEMA_NLI_LABELS, TEMA_VALIDATION_LABELS, TEMAS_ENEM, ENGLISH_SOURCES,
)

_DESC_TO_THEME    = {v: k for k, v in TEMA_NLI_LABELS.items()}
_CANDIDATE_LABELS = list(TEMA_NLI_LABELS.values())

_pipeline  = None
BATCH_SIZE = 16

_kw_re_cache: Dict[str, re.Pattern] = {}


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower())
    return re.sub(r"[̀-ͯ]", "", text)


def _kw_in_text(kw_norm: str, text_norm: str) -> bool:
    """
    Match de palavra inteira para keywords curtas ('ia', 'sus', 'cop')
    para evitar falsos positivos em substrings ('principal', 'jesus', 'corpo').
    Frases multi-palavra usam substring simples.
    """
    if " " in kw_norm:
        return kw_norm in text_norm
    if kw_norm not in _kw_re_cache:
        _kw_re_cache[kw_norm] = re.compile(
            r"(?<![a-z])" + re.escape(kw_norm) + r"(?![a-z])"
        )
    return bool(_kw_re_cache[kw_norm].search(text_norm))


def _has_theme_keyword(article: Dict, tema: str) -> bool:
    """Verifica se ao menos 1 keyword do tema aparece no título+resumo."""
    if article.get("fonte") in ENGLISH_SOURCES:
        return True
    keywords = TEMAS_ENEM.get(tema, [])
    if not keywords:
        return True
    text_norm = _normalize(f"{article['titulo']} {article['resumo']}")
    return any(_kw_in_text(_normalize(kw), text_norm) for kw in keywords)


def _best_keyword_tema(article: Dict) -> str | None:
    """Tema com mais keywords encontradas — fallback quando Stage 1 erra o tema."""
    if article.get("fonte") in ENGLISH_SOURCES:
        return None
    text_norm = _normalize(f"{article['titulo']} {article['resumo']}")
    best_tema, best_count = None, 0
    for candidate_tema, keywords in TEMAS_ENEM.items():
        count = sum(1 for kw in keywords if _kw_in_text(_normalize(kw), text_norm))
        if count > best_count:
            best_count, best_tema = count, candidate_tema
    return best_tema if best_count > 0 else None


def _get_pipeline():
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline
        import torch
        device    = 0 if torch.cuda.is_available() else -1
        _pipeline = pipeline(
            "zero-shot-classification",
            model=NLI_MODEL,
            device=device,
            multi_label=False,
        )
    return _pipeline


def classify(articles: List[Dict], console=None) -> List[Dict]:
    """
    Classificação em 2 estágios — todo artigo recebe um tema ENEM, sem exceção.

    Estágio 1 (batch NLI):
      - Artigos com score >= NLI_THRESHOLD → candidatos ao Estágio 2
      - Artigos abaixo → recebem o tema argmax diretamente (baixa confiança)

    Estágio 2 (validação individual):
      - Camada A: keyword sanity check; se o tema predito falha, busca o melhor
        tema por keywords antes de prosseguir
      - Camada B: NLI binário com label específico (threshold NLI_VALIDATION_THRESHOLD)
      - Se rejeitar: usa o tema do Stage 1 mesmo assim (melhor guess disponível)
    """
    import torch
    clf = _get_pipeline()

    if console:
        device_label = "GPU — CUDA" if torch.cuda.is_available() else "CPU — sem GPU (processamento mais lento)"
        console.print(f"  [dim]Dispositivo: {device_label}[/]")

    total  = len(articles)
    texts  = [f"{a['titulo']}. {a['resumo'][:300]}" for a in articles]
    results = []

    for start in range(0, total, BATCH_SIZE):
        batch_texts = texts[start: start + BATCH_SIZE]
        try:
            batch_out = clf(batch_texts, candidate_labels=_CANDIDATE_LABELS, batch_size=BATCH_SIZE)
            if isinstance(batch_out, dict):
                batch_out = [batch_out]
            results.extend(batch_out)
        except Exception:
            for text in batch_texts:
                try:
                    results.append(clf(text, candidate_labels=_CANDIDATE_LABELS))
                except Exception:
                    results.append({"labels": _CANDIDATE_LABELS, "scores": [1 / len(_CANDIDATE_LABELS)] * len(_CANDIDATE_LABELS)})

        done = min(start + BATCH_SIZE, total)
        if console:
            console.print(f"  [dim]Estágio 1 — {done}/{total}[/]")

    candidates = []
    for article, result in zip(articles, results):
        top_desc  = result["labels"][0]
        top_score = result["scores"][0]
        top_label = _DESC_TO_THEME.get(top_desc, top_desc)

        article["_s1_tema"]  = top_label
        article["_s1_score"] = top_score
        article["_s1_desc"]  = top_desc

        if top_score >= NLI_THRESHOLD:
            candidates.append(article)
        else:
            # Abaixo do threshold — usa argmax como melhor palpite
            article["tema_enem"] = top_label
            article["score_ml"]  = round(top_score * 100, 1)

    # ── Estágio 2: valida candidatos ──────────────────────────────────────────
    confirmed = redirected = used_s1 = 0

    for article in candidates:
        tema  = article["_s1_tema"]
        score = article["_s1_score"]

        # Camada A: keyword check — redireciona se necessário
        if not _has_theme_keyword(article, tema):
            alt = _best_keyword_tema(article)
            if alt:
                tema = alt
                redirected += 1

        # Camada B: NLI binário
        val_label = TEMA_VALIDATION_LABELS.get(tema, article["_s1_desc"])
        text      = f"{article['titulo']}. {article['resumo'][:300]}"
        try:
            result = clf(
                text,
                candidate_labels=[val_label, "outro assunto não relacionado"],
                hypothesis_template="Este texto é sobre {}.",
            )
            val_score = (
                result["scores"][0]
                if result["labels"][0] == val_label
                else result["scores"][1]
            )
        except Exception:
            val_score = 0.0

        if val_score >= NLI_VALIDATION_THRESHOLD:
            article["tema_enem"] = tema
            article["score_ml"]  = round(score * 100, 1)
            confirmed += 1
        else:
            # Stage 2 rejeitou — usa Stage 1 como melhor palpite
            article["tema_enem"] = article["_s1_tema"]
            article["score_ml"]  = round(score * 100, 1)
            used_s1 += 1

    if console:
        parts = [f"{confirmed} confirmados (alta confiança)"]
        if redirected:
            parts.append(f"{redirected} redirecionados por keyword")
        if used_s1:
            parts.append(f"{used_s1} com melhor palpite Stage 1")
        low = total - len(candidates)
        if low:
            parts.append(f"{low} abaixo do threshold (argmax direto)")
        console.print(f"  [dim]Estágio 2 — {' | '.join(parts)}[/]")

    for article in articles:
        article.pop("_s1_tema",  None)
        article.pop("_s1_score", None)
        article.pop("_s1_desc",  None)

    return articles


def enrich_fallbacks(articles: List[Dict], console=None, top_n: int = 10) -> List[Dict]:
    """Mantido para compatibilidade — sem efeito com a nova classificação."""
    return articles
