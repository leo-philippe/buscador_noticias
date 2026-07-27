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
    Match keyword contra texto normalizado.
    Frases (com espaço): substring simples.
    Palavras únicas: match de palavra inteira para evitar que 'ia', 'sus', 'cop'
    batam em substrings de palavras aleatórias ('principal', 'jesus', 'corpo').
    """
    if " " in kw_norm:
        return kw_norm in text_norm
    if kw_norm not in _kw_re_cache:
        _kw_re_cache[kw_norm] = re.compile(
            r"(?<![a-z])" + re.escape(kw_norm) + r"(?![a-z])"
        )
    return bool(_kw_re_cache[kw_norm].search(text_norm))


def _has_theme_keyword(article: Dict, tema: str) -> bool:
    """
    Sanity check: ao menos 1 keyword do tema deve aparecer no título+resumo.
    Artigos em inglês (BBC News, Al Jazeera, Guardian) pulam esse check —
    as keywords estão em português e não casariam mesmo para artigos legítimos.
    """
    if article.get("fonte") in ENGLISH_SOURCES:
        return True  # NLI já valida; não dá para checar keywords em PT num texto EN
    keywords = TEMAS_ENEM.get(tema, [])
    if not keywords:
        return True
    text_norm = _normalize(f"{article['titulo']} {article['resumo']}")
    return any(_kw_in_text(_normalize(kw), text_norm) for kw in keywords)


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


def _stage1_batch(clf, articles: List[Dict], console=None) -> List[Dict]:
    """
    Estágio 1 — argmax sobre os 23 temas em batch.
    Artigos com score < NLI_THRESHOLD → marcados Fora do Escopo.
    Artigos acima → candidatos ao Estágio 2.
    """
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
                    results.append({"labels": ["Erro"], "scores": [0.0]})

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
            article["tema_enem"] = "Fora do Escopo"
            article["score_ml"]  = round(top_score * 100, 1)

    return candidates


def _best_keyword_tema(article: Dict) -> str | None:
    """
    Retorna o tema ENEM com mais keywords encontradas no título+resumo do artigo.
    Retorna None se nenhum tema tiver sequer 1 keyword.
    Usado quando o tema predito pelo Stage 1 falha no sanity check.
    """
    if article.get("fonte") in ENGLISH_SOURCES:
        return None  # artigos em inglês não usam keyword fallback
    text_norm = _normalize(f"{article['titulo']} {article['resumo']}")
    best_tema, best_count = None, 0
    for candidate_tema, keywords in TEMAS_ENEM.items():
        count = sum(1 for kw in keywords if _kw_in_text(_normalize(kw), text_norm))
        if count > best_count:
            best_count, best_tema = count, candidate_tema
    return best_tema if best_count > 0 else None


def _stage2_validate(clf, candidates: List[Dict], console=None) -> None:
    """
    Estágio 2 — duas camadas de validação por artigo:
      Camada A (sanity check): ao menos 1 keyword do tema no texto.
        Se o tema predito falha, busca o melhor tema alternativo por keyword.
        Só rejeita se NENHUM tema tiver keyword match.
      Camada B (NLI binário): usa TEMA_VALIDATION_LABELS (mais específico que Stage 1)
                               threshold: NLI_VALIDATION_THRESHOLD (0.62)
    Modifica os artigos in-place.
    """
    confirmed = rejected_kw = rejected_nli = 0

    for article in candidates:
        tema  = article["_s1_tema"]
        score = article["_s1_score"]

        # ── Camada A: keyword sanity check ────────────────────────────────────
        if not _has_theme_keyword(article, tema):
            # Tema predito não tem keyword match — tenta encontrar alternativa
            alt = _best_keyword_tema(article)
            if alt is None:
                article["tema_enem"] = "Fora do Escopo"
                article["score_ml"]  = round(score * 100, 1)
                rejected_kw += 1
                continue
            # Redireciona para o tema com maior cobertura de keywords
            tema = alt

        # ── Camada B: NLI binário com label específico ─────────────────────────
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
            article["tema_enem"] = "Fora do Escopo"
            article["score_ml"]  = round(score * 100, 1)
            rejected_nli += 1

    if console and (confirmed + rejected_kw + rejected_nli) > 0:
        parts = [f"{confirmed} confirmados"]
        if rejected_kw:
            parts.append(f"{rejected_kw} rejeitados (sem keyword)")
        if rejected_nli:
            parts.append(f"{rejected_nli} rejeitados (NLI)")
        console.print(f"  [dim]Estágio 2 — {' | '.join(parts)}[/]")


def classify(articles: List[Dict], console=None) -> List[Dict]:
    """
    Classificação em 2 estágios:
      Estágio 1 (batch)      → argmax sobre 23 temas, threshold 0.30
      Estágio 2 (individual) → keyword sanity check + NLI binário específico, threshold 0.62
    Só recebe tema ENEM quem passa nos dois estágios.
    """
    import torch
    clf = _get_pipeline()

    if console:
        device_label = "GPU — CUDA" if torch.cuda.is_available() else "CPU — sem GPU (processamento mais lento)"
        console.print(f"  [dim]Dispositivo: {device_label}[/]")

    candidates = _stage1_batch(clf, articles, console)

    if candidates:
        _stage2_validate(clf, candidates, console)

    for article in articles:
        article.pop("_s1_tema",  None)
        article.pop("_s1_score", None)
        article.pop("_s1_desc",  None)

    return articles


def enrich_fallbacks(articles: List[Dict], console=None, top_n: int = 10) -> List[Dict]:
    """
    Fase 4.5 — tenta reclassificar os melhores artigos "Fora do Escopo" buscando
    o conteúdo completo da URL e repassando pelo NLI com texto mais rico (~1200 chars).
    Processa apenas os top_n artigos com maior score_ml que ainda estão fora do escopo.
    """
    from collectors.article_fetcher import fetch_article_text

    fora       = [a for a in articles if a.get("tema_enem") == "Fora do Escopo"]
    candidates = sorted(fora, key=lambda a: a.get("score_ml", 0), reverse=True)[:top_n]

    if not candidates:
        return articles

    clf          = _get_pipeline()
    enriched     = 0
    sem_conteudo = 0

    for article in candidates:
        url       = article.get("link", "")
        full_text = fetch_article_text(url)

        if not full_text or len(full_text) < 200:
            sem_conteudo += 1
            continue

        text_nli = f"{article['titulo']}. {full_text[:1200]}"

        # Stage 1 com texto completo
        try:
            result    = clf(text_nli, candidate_labels=_CANDIDATE_LABELS)
            top_desc  = result["labels"][0]
            top_score = result["scores"][0]
            top_label = _DESC_TO_THEME.get(top_desc, top_desc)
        except Exception:
            sem_conteudo += 1
            continue

        if top_score < NLI_THRESHOLD:
            sem_conteudo += 1
            continue

        # Keyword sanity check — usa o texto completo baixado (não só title+resumo)
        if article.get("fonte") not in ENGLISH_SOURCES:
            keywords  = TEMAS_ENEM.get(top_label, [])
            text_norm = _normalize(text_nli)
            if keywords and not any(_normalize(kw) in text_norm for kw in keywords):
                sem_conteudo += 1
                continue

        # Stage 2: validação binária com label específico
        val_label = TEMA_VALIDATION_LABELS.get(top_label, top_desc)
        try:
            val_res   = clf(
                text_nli,
                candidate_labels=[val_label, "outro assunto não relacionado"],
                hypothesis_template="Este texto é sobre {}.",
            )
            val_score = (
                val_res["scores"][0]
                if val_res["labels"][0] == val_label
                else val_res["scores"][1]
            )
        except Exception:
            val_score = 0.0

        if val_score >= NLI_VALIDATION_THRESHOLD:
            article["tema_enem"] = top_label
            article["score_ml"]  = round(top_score * 100, 1)
            enriched += 1
        else:
            sem_conteudo += 1

    if console:
        msg = f"{enriched} reclassificados" if enriched else "nenhum reclassificado"
        console.print(f"  [dim]Enriquecimento — {msg} | {sem_conteudo} fora do escopo ENEM mesmo com conteúdo completo[/]")

    return articles
