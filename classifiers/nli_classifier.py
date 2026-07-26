from typing import List, Dict
from config import NLI_MODEL, NLI_THRESHOLD, TEMAS_ENEM, TEMA_NLI_LABELS

# Map description → theme name (used after classification to restore the original name)
_DESC_TO_THEME = {v: k for k, v in TEMA_NLI_LABELS.items()}
_CANDIDATE_LABELS = list(TEMA_NLI_LABELS.values())

# Loaded lazily so the import is fast even when the model is not needed
_pipeline = None


def _get_pipeline():
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline
        import torch
    device = 0 if torch.cuda.is_available() else -1
    _pipeline = pipeline(
            "zero-shot-classification",
            model=NLI_MODEL,
            device=device,
            multi_label=False,
        )
    return _pipeline


BATCH_SIZE = 16  # Articles processed together — faster on CPU via matrix ops


def classify(articles: List[Dict], console=None) -> List[Dict]:
    clf = _get_pipeline()
    total = len(articles)
    texts = [f"{a['titulo']}. {a['resumo'][:300]}" for a in articles]

    results = []
    for start in range(0, total, BATCH_SIZE):
        batch_texts = texts[start : start + BATCH_SIZE]
        try:
            batch_results = clf(batch_texts, candidate_labels=_CANDIDATE_LABELS, batch_size=BATCH_SIZE)
            # Single item returns dict; list returns list of dicts
            if isinstance(batch_results, dict):
                batch_results = [batch_results]
            results.extend(batch_results)
        except Exception as e:
            # Fallback: classify one by one inside the batch
            for text in batch_texts:
                try:
                    results.append(clf(text, candidate_labels=_CANDIDATE_LABELS))
                except Exception:
                    results.append({"labels": ["Erro"], "scores": [0.0]})

        done = min(start + BATCH_SIZE, total)
        if console:
            console.print(f"  [dim]Classificados: {done}/{total}[/]")

    for article, result in zip(articles, results):
        top_desc: str  = result["labels"][0]
        top_score: float = result["scores"][0]
        # Restore the clean theme name from the description
        top_label = _DESC_TO_THEME.get(top_desc, top_desc)
        article["tema_enem"] = top_label if top_score >= NLI_THRESHOLD else "Fora do Escopo"
        article["score_ml"] = round(top_score * 100, 1)

    return articles
