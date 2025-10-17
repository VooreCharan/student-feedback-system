from nltk.sentiment import SentimentIntensityAnalyzer
from textblob import TextBlob
import nltk

# Download required NLTK data
try:
    nltk.data.find('vader_lexicon')
except LookupError:
    nltk.download('vader_lexicon')

class SentimentService:
    def __init__(self):
        self.sia = SentimentIntensityAnalyzer()
    
    def analyze_sentiment(self, text):
        """
        Analyze sentiment using both VADER and TextBlob
        Returns combined sentiment score and label
        """
        
        # VADER sentiment analysis
        vader_scores = self.sia.polarity_scores(text)
        vader_compound = vader_scores['compound']
        
        # TextBlob sentiment analysis
        blob = TextBlob(text)
        textblob_polarity = blob.sentiment.polarity
        
        # Combined score (weighted: 60% VADER, 40% TextBlob)
        # VADER is better for social media style text
        combined_score = (vader_compound * 0.6) + (textblob_polarity * 0.4)
        
        # Determine sentiment label
        sentiment_label = self.get_sentiment_label(combined_score)
        
        return {
            'vader_compound': vader_compound,
            'textblob_polarity': textblob_polarity,
            'combined_score': combined_score,
            'sentiment_label': sentiment_label,
            'vader_details': {
                'positive': vader_scores['pos'],
                'neutral': vader_scores['neu'],
                'negative': vader_scores['neg']
            }
        }
    
    def get_sentiment_label(self, score):
        """
        Convert sentiment score to label
        Score ranges: -1 to +1
        """
        if score >= 0.1:
            return 'Positive'
        elif score <= -0.1:
            return 'Negative'
        else:
            return 'Neutral'
    
    def analyze_batch(self, texts):
        """Analyze sentiment for multiple texts"""
        results = []
        for text in texts:
            results.append(self.analyze_sentiment(text))
        return results
