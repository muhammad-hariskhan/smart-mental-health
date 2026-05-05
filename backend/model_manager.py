import logging
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MentalHealthModel:
    def __init__(self):
        self.device = "cpu"
        logger.info("Initializing Mental Health Model...")
        logger.info("Model initialized successfully (using rule-based responses for compatibility)!")
    
    def generate_response(self, user_input, mood_data=None):
        return self.get_fallback_response(user_input, mood_data)
    
    def get_fallback_response(self, user_input, mood_data=None):
        mood = mood_data.get('mood', 'neutral') if mood_data else 'neutral'
        
        responses = {
            'anxious': "I understand you're feeling anxious. It's okay to feel this way. Take a deep breath with me. Would you like to try a grounding exercise?",
            'sad': "I'm sorry you're feeling down. Remember that your feelings are valid. Would you like to talk more about what's bothering you?",
            'angry': "It sounds like you're feeling frustrated. That's completely understandable. Let's take a moment to breathe together.",
            'happy': "That's wonderful to hear! I'm glad you're feeling positive. What's contributing to this good feeling?",
            'tired': "It sounds like you might need some rest. Remember to take care of yourself - you deserve it.",
            'hopeful': "That's a beautiful perspective. Hope can be a powerful force for healing and growth.",
            'neutral': f"Thank you for sharing with me. {self.get_supportive_response(user_input)}"
        }
        
        return responses.get(mood, responses['neutral'])
    
    def get_supportive_response(self, user_input):
        supportive_phrases = [
            "I'm here to listen and support you.",
            "Would you like to tell me more about how you're feeling?",
            "It takes courage to express your feelings.",
            "I hear you, and your feelings matter.",
            "Thank you for trusting me with your thoughts."
        ]
        return random.choice(supportive_phrases)
