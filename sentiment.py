from typing import Dict
from textblob import TextBlob
from nltk.sentiment import SentimentIntensityAnalyzer
import nltk

# ensure VADER is available at runtime
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except:
    nltk.download('vader_lexicon')

_sia = SentimentIntensityAnalyzer()

def sentiment(text: str) -> Dict:
    blob = TextBlob(text)
    vader = _sia.polarity_scores(text)
    return {
        "textblob": {"polarity": blob.sentiment.polarity, "subjectivity": blob.sentiment.subjectivity},
        "vader": vader
    }
