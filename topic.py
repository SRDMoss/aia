from typing import Dict, Any, List
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer

def lda_topics(text: str, n_topics: int = 5, n_top_words: int = 10) -> Dict[str, Any]:
    vec = CountVectorizer(stop_words='english', max_features=5000)
    X = vec.fit_transform([text])
    lda = LatentDirichletAllocation(n_components=n_topics, random_state=42, learning_method='online', max_iter=5)
    lda.fit(X)
    feature_names = vec.get_feature_names_out()
    topics = []
    for topic in lda.components_:
        top = topic.argsort()[-n_top_words:][::-1]
        topics.append([feature_names[i] for i in top])
    return {"topics": topics}
