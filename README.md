# Article Insight Assistant (AIA) — Enhanced

This version adds **richer regex** beyond punctuation removal (header/metadata detection, citation/URL/email extraction, sectionizing, de-hyphenation, quote normalization, bullet/numbered list parsing) and ships a **Flask UI** so users can paste an article and get results.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -U pip
pip install -r requirements.txt

# one-time model/tokenizer downloads
python - <<'PY'
import nltk, spacy
for p in ["punkt","averaged_perceptron_tagger","maxent_ne_chunker","words","vader_lexicon","stopwords"]:
    try: nltk.download(p)
    except: pass
try: spacy.load("en_core_web_sm")
except: 
    import subprocess, sys; subprocess.check_call([sys.executable,"-m","spacy","download","en_core_web_sm"])
PY

# run the app
export FLASK_APP=app:app && flask run    # Windows PowerShell: $env:FLASK_APP="app:app"; flask run
```

Open http://127.0.0.1:5000, paste an article, and analyze.

## Files
- `app.py` — Flask UI & API.
- `pipeline.py` — glues preprocessing, NLP, and vectorization.
- `preprocess.py` — **richer regex** cleaning + metadata extraction + sectionizing.
- `pos_ner.py`, `sentiment.py`, `vectorize.py`, `topic.py`, `classify.py` — analysis modules.
- `requirements.txt` — deps.

## Notes
- The job email emphasized *linguistics-first*, not ML. This pipeline focuses on **rule-based** text manipulation, linguistic analysis, and classic vectorization (BoW/TF‑IDF). Topic modeling and classifiers are optional and can be disabled in the UI.
- All heavy ML/DL is OFF by default.
