import unicodedata
import re
from typing import List, Dict
from config import NLI_MODEL, TEMA_NLI_LABELS, ENGLISH_SOURCES

_DESC_TO_THEME    = {v: k for k, v in TEMA_NLI_LABELS.items()}
_CANDIDATE_LABELS = list(TEMA_NLI_LABELS.values())

_pipeline  = None
BATCH_SIZE = 16


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower())
    return re.sub(r"[̀-ͯ]", "", text)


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
    Classifica cada artigo no melhor tema ENEM via NLI zero-shot (argmax).
    Todo artigo recebe um tema — não existe 'Fora do Escopo'.
    score_ml indica a confiança do modelo (0-100%).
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
            console.print(f"  [dim]Classificando — {done}/{total}[/]")

    for article, result in zip(articles, results):
        top_desc  = result["labels"][0]
        top_score = result["scores"][0]
        top_label = _DESC_TO_THEME.get(top_desc, top_desc)
        article["tema_enem"] = top_label
        article["score_ml"]  = round(top_score * 100, 1)

    if console:
        console.print(f"  [dim]{total} artigos classificados[/]")

    return articles


def enrich_fallbacks(articles: List[Dict], console=None, top_n: int = 10) -> List[Dict]:
    """
    Fase 4.5 — sem efeito: não há mais 'Fora do Escopo' para reclassificar.
    Mantido para compatibilidade com buscar_noticias.py.
    """
    if console:
        console.print("  [dim]Nenhum fallback — todos os artigos já têm tema ENEM[/]")
    return articles
