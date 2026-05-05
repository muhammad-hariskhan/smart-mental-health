from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from textblob import TextBlob
import random
import os

app = Flask(__name__, static_folder='frontend')
CORS(app)

# Simple mood analyzer
class MoodAnalyzer:
    def analyze(self, text):
        blob = TextBlob(text)
        sentiment = blob.sentiment.polarity
        
        text_lower = text.lower()
        if any(w in text_lower for w in ['anxious', 'worry', 'nervous', 'panic', 'scared']):
            return {'mood': 'anxious', 'score': -0.6}
        elif any(w in text_lower for w in ['sad', 'depressed', 'lonely', 'crying']):
            return {'mood': 'sad', 'score': -0.5}
        elif any(w in text_lower for w in ['happy', 'joy', 'excited', 'great']):
            return {'mood': 'happy', 'score': 0.7}
        elif any(w in text_lower for w in ['angry', 'mad', 'frustrated']):
            return {'mood': 'angry', 'score': -0.4}
        elif any(w in text_lower for w in ['tired', 'exhausted']):
            return {'mood': 'tired', 'score': -0.2}
        else:
            return {'mood': 'neutral', 'score': sentiment}

analyzer = MoodAnalyzer()

# Serve frontend
@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('frontend', path)

# API endpoints
@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        message = data.get('message', '')
        
        # Crisis check
        if any(w in message.lower() for w in ['suicide', 'kill myself', 'hurt myself', 'emergency']):
            return jsonify({
                'response': '⚠️ Your safety matters. Please call 988 immediately for help. You are not alone.',
                'is_crisis': True,
                'mood_analysis': {'mood': 'crisis', 'score': -1}
            })
        
        # Analyze mood
        mood_data = analyzer.analyze(message)
        
        # Generate response
        responses = {
            'anxious': "I hear your anxiety. Take a deep breath. You're safe. Would you like to talk more?",
            'sad': "I'm sorry you're feeling down. I'm here to listen. What's been on your mind?",
            'happy': "That's wonderful! I'm glad you're feeling positive. Tell me more!",
            'angry': "It's okay to feel angry. Let's take a moment to breathe together.",
            'tired': "Remember to rest and take care of yourself. You deserve it.",
            'neutral': "Thank you for sharing. I'm here to support you. How can I help?"
        }
        
        response = responses.get(mood_data['mood'], responses['neutral'])
        response += " 💙"
        
        return jsonify({
            'response': response,
            'is_crisis': False,
            'mood_analysis': mood_data
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/resources')
def resources():
    return jsonify({
        'resources': [
            {'name': '988 Suicide & Crisis Lifeline', 'phone': '988', 'description': '24/7 free support'},
            {'name': 'Crisis Text Line', 'phone': 'Text HOME to 741741', 'description': '24/7 crisis counseling'},
            {'name': 'NAMI Helpline', 'phone': '1-800-950-6264', 'description': 'Mental health support'}
        ]
    })

if __name__ == '__main__':
    print('=' * 50)
    print('🧠 MindMate Mental Health Companion')
    print('=' * 50)
    print('✅ Server running on: http://localhost:5000')
    print('📱 Open this link in your browser')
    print('=' * 50)
    app.run(debug=True, port=5000)
