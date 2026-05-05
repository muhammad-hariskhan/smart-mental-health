from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from textblob import TextBlob
import random
import re

app = Flask(__name__, static_folder='frontend')
CORS(app)

class SmartMoodAnalyzer:
    def analyze(self, text):
        text_lower = text.lower()
        blob = TextBlob(text)
        sentiment = blob.sentiment.polarity
        
        # Detailed mood detection
        if any(w in text_lower for w in ['angry', 'mad', 'frustrated', 'annoyed', 'rage', 'furious']):
            return 'angry', -0.6
        elif any(w in text_lower for w in ['anxious', 'worry', 'nervous', 'panic', 'scared', 'stressed']):
            return 'anxious', -0.5
        elif any(w in text_lower for w in ['sad', 'depressed', 'lonely', 'crying', 'unhappy', 'miserable']):
            return 'sad', -0.5
        elif any(w in text_lower for w in ['happy', 'joy', 'excited', 'great', 'wonderful', 'amazing']):
            return 'happy', 0.7
        elif any(w in text_lower for w in ['tired', 'exhausted', 'drained', 'fatigued']):
            return 'tired', -0.3
        elif any(w in text_lower for w in ['hopeful', 'optimistic', 'encouraged']):
            return 'hopeful', 0.5
        else:
            if sentiment > 0.3:
                return 'positive', sentiment
            elif sentiment < -0.3:
                return 'negative', sentiment
            else:
                return 'neutral', sentiment

analyzer = SmartMoodAnalyzer()

# Context-aware responses
responses = {
    'angry': [
        "I hear your anger. It's a valid emotion. Would you like to talk about what's making you feel this way?",
        "Anger often signals that something needs to change. What would help you feel better right now?",
        "Take a deep breath with me. It's okay to be angry. Let's work through this together."
    ],
    'anxious': [
        "Anxiety can be overwhelming. Let's try a quick grounding exercise: Name 3 things you can see right now.",
        "I hear your worry. Remember to breathe slowly. You've gotten through difficult feelings before.",
        "Would you like to talk about what's causing your anxiety? Sometimes sharing helps lighten the load."
    ],
    'sad': [
        "I'm sorry you're feeling this way. Your feelings matter. Would you like to tell me more?",
        "Sadness is hard, but remember - you're not alone. I'm here with you.",
        "Sometimes just acknowledging our sadness helps. Is there anything that might bring you a little comfort right now?"
    ],
    'happy': [
        "That's wonderful to hear! What's making you feel happy today?",
        "I love hearing your happiness! Celebrate these good moments - you deserve them.",
        "Your positive energy is contagious! Keep holding onto these good feelings."
    ],
    'tired': [
        "Listen to your body. When was the last time you took a real break?",
        "Rest isn't a luxury - it's necessary. Can you take a few minutes for yourself right now?",
        "Exhaustion is your body asking for care. What's one small thing you can do to rest?"
    ],
    'hopeful': [
        "Hope is powerful. What's giving you that optimistic feeling?",
        "I'm glad you're feeling hopeful. That strength will carry you through challenges.",
        "Hold onto that hope - it's a beautiful thing. What are you looking forward to?"
    ],
    'positive': [
        "That's great to hear! Keep that positive energy flowing.",
        "I'm happy you're feeling good. What else is going well in your life?",
        "Positivity makes such a difference. Thanks for sharing your good mood!"
    ],
    'negative': [
        "I hear you're having a tough time. Remember that difficult feelings don't last forever.",
        "It's okay to not be okay. I'm here to listen without judgment.",
        "Would you like to talk about what's bothering you? Sometimes it helps to get it out."
    ],
    'neutral': [
        "Thanks for reaching out. What's on your mind today?",
        "I'm here whenever you want to talk. How can I support you?",
        "Sometimes we just need someone to listen. I'm here for that."
    ]
}

# Helper functions for specific situations
def get_anger_management_tips():
    tips = [
        "💡 Try taking 5 deep breaths before responding to what's upsetting you.",
        "💡 Step away from the situation for 5 minutes if you can.",
        "💡 Write down what's making you angry - getting it out on paper helps.",
        "💡 Try tensing and relaxing each muscle group from your toes to your head."
    ]
    return random.choice(tips)

def get_anxiety_relief():
    relief = [
        "🌬️ Try the 4-7-8 breath: Inhale for 4 seconds, hold for 7, exhale for 8.",
        "👀 Name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, 1 you can taste.",
        "🎵 Listen to a calming song or nature sounds for 2 minutes.",
        "✍️ Write down what you're worried about, then write what you can control about it."
    ]
    return random.choice(relief)

@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('frontend', path)

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'message': 'MindMate is ready to help!'})

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        message = data.get('message', '')
        
        # Crisis check
        crisis_words = ['suicide', 'kill myself', 'hurt myself', 'end my life', 'want to die', 'self harm', '988']
        if any(word in message.lower() for word in crisis_words):
            return jsonify({
                'response': '⚠️ YOUR SAFETY IS THE PRIORITY ⚠️\n\nPlease reach out immediately:\n\n📞 988 Suicide & Crisis Lifeline: Call or text 988 (24/7)\n💬 Crisis Text Line: Text HOME to 741741\n\nYou are not alone. Help is available right now. You matter.',
                'is_crisis': True,
                'mood': 'crisis'
            })
        
        # Analyze mood
        mood, score = analyzer.analyze(message)
        
        # Get base response
        possible_responses = responses.get(mood, responses['neutral'])
        response = random.choice(possible_responses)
        
        # Add specific tips for certain moods
        if mood == 'angry' and 'how to fix' in message.lower():
            response += f"\n\n{get_anger_management_tips()}"
        elif mood == 'anxious' and ('how' in message.lower() or 'fix' in message.lower()):
            response += f"\n\n{get_anxiety_relief()}"
        elif mood == 'angry':
            response += f"\n\n{get_anger_management_tips()}"
        elif mood == 'anxious':
            response += f"\n\n{get_anxiety_relief()}"
        
        # Add supportive emoji
        endings = [" 💙", " 🌟", " 💪", " 🌈", " 🫂", " ✨"]
        response += random.choice(endings)
        
        return jsonify({
            'response': response,
            'is_crisis': False,
            'mood': mood,
            'score': score
        })
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print('=' * 60)
    print('🧠 MindMate - Enhanced Contextual Version')
    print('=' * 60)
    print('✅ Server running on: http://localhost:5000')
    print('📱 Open your browser and start chatting!')
    print('💡 Try: "I\'m angry", "How can I fix my anxiety?"')
    print('=' * 60)
    app.run(debug=True, port=5000)
