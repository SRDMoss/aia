from typing import Dict, Any
from preprocess import preprocess
from pos_ner import pos_ner
from sentiment import sentiment
from vectorize import vectorize_text
from classify import rule_based_labels
from topic import lda_topics

def run_pipeline(text: str, do_topics: bool = False) -> Dict[str, Any]:
    pre = preprocess(text)
    posner = pos_ner(pre["text_clean"])
    sent = sentiment(pre["text_clean"])
    vecs = vectorize_text(pre["text_clean"])
    result = {
        "preprocess": pre,
        "pos_ner": posner,
        "sentiment": sent,
        "vectorization": {"bow_vocab_size": len(vecs["bow_vocab"]), "tfidf_vocab_size": len(vecs["tfidf_vocab"])},
        "labels": rule_based_labels(pre["text_clean"])
    }
    if do_topics:
        try:
            result["topics"] = lda_topics(pre["text_clean"])
        except Exception as e:
            result["topics_error"] = str(e)
    return result
