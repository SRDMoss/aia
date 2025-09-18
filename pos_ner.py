from typing import Dict, Any, List, Tuple
import spacy

_nlp = None
def nlp():
    global _nlp
    if _nlp is None:
        try:
            _nlp = spacy.load("en_core_web_sm")
        except OSError as e:
            raise RuntimeError("spaCy model 'en_core_web_sm' not installed. Run: python -m spacy download en_core_web_sm") from e
    return _nlp

def pos_ner(text: str) -> Dict[str, Any]:
    doc = nlp()(text)
    pos = [(t.text, t.lemma_, t.pos_, t.tag_) for t in doc]
    ents = [(e.text, e.label_) for e in doc.ents]
    return {"pos": pos, "entities": ents}
