from typing import Dict, Any
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

def get_vectorizers(ngram_range=(1,2), max_features=5000):
    bow = CountVectorizer(ngram_range=ngram_range, max_features=max_features, stop_words='english')
    tfidf = TfidfVectorizer(ngram_range=ngram_range, max_features=max_features, stop_words='english')
    return bow, tfidf

def vectorize_text(text: str, ngram_range=(1,2), max_features=5000) -> Dict[str, Any]:
    bow, tfidf = get_vectorizers(ngram_range, max_features)
    bow_mat = bow.fit_transform([text])
    tfidf_mat = tfidf.fit_transform([text])
    return {
        "bow_vocab": bow.vocabulary_,
        "tfidf_vocab": tfidf.vocabulary_,
        "bow": bow_mat,
        "tfidf": tfidf_mat
    }
