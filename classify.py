from typing import Dict, List

RULES = {
    "opinion": ["i think", "in my view", "personally", "we believe"],
    "news": ["according to", "report says", "said that", "officials", "spokesperson"],
    "research": ["method", "dataset", "experiment", "hypothesis", "statistical", "significant"],
}

def rule_based_labels(text: str) -> Dict[str, float]:
    t = text.lower()
    scores = {}
    for label, kws in RULES.items():
        scores[label] = sum(1 for kw in kws if kw in t) / (len(kws) or 1)
    return scores
