from textblob import TextBlob
import re

class MoodAnalyzer:
    def __init__(self):
        self.mood_keywords = {
            'anxious': ['anxious', 'worry', 'nervous', 'panic', 'scared', 'fear', 'stress', 'overwhelmed'],
            'sad': ['sad', 'depressed', 'hopeless', 'lonely', 'empty', 'miserable', 'grief', 'crying'],
            'angry': ['angry', 'mad', 'frustrated', 'annoyed', 'rage', 'furious', 'irritated'],
            'happy': ['happy', 'joy', 'excited', 'grateful', 'wonderful', 'great', 'fantastic', 'peaceful'],
            'tired': ['tired', 'exhausted', 'drained', 'fatigued', 'burnout', 'sleepy'],
            'hopeful': ['hopeful', 'optimistic', 'encouraged', 'positive', 'better']
        }
    
    def analyze_sentiment(self, text):
        blob = TextBlob(text)
        sentiment_score = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        
        if sentiment_score > 0.3:
            sentiment = 'positive'
        elif sentiment_score < -0.3:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        return {
            'sentiment': sentiment,
            'score': sentiment_score,
            'subjectivity': subjectivity
        }
    
    def detect_mood(self, text):
        text_lower = text.lower()
        detected_moods = []
        
        for mood, keywords in self.mood_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    detected_moods.append(mood)
                    break
        
        unique_moods = []
        for mood in detected_moods:
            if mood not in unique_moods:
                unique_moods.append(mood)
        
        return unique_moods if unique_moods else ['neutral']
    
    def get_mood_score(self, text):
        sentiment = self.analyze_sentiment(text)
        mood_patterns = self.detect_mood(text)
        
        base_score = sentiment['score']
        
        mood_weights = {
            'happy': 0.3,
            'hopeful': 0.2,
            'neutral': 0,
            'tired': -0.1,
            'sad': -0.3,
            'anxious': -0.3,
            'angry': -0.2
        }
        
        adjustment = 0
        for mood in mood_patterns:
            adjustment += mood_weights.get(mood, 0)
        
        final_score = min(1.0, max(-1.0, base_score + adjustment))
        
        return {
            'score': final_score,
            'mood': mood_patterns[0] if mood_patterns else 'neutral',
            'detected_moods': mood_patterns
        }
