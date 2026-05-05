from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from textblob import TextBlob
import random
import os

app = Flask(__name__, static_folder='frontend')
CORS(app)

class MoodAnalyzer:
    def analyze(self, text):
        blob = TextBlob(text)
        sentiment = blob.sentiment.polarity
        text_lower = text.lower()
        
        # Better mood detection with more keywords
        if any(w in text_lower for w in ['anxious', 'worry', 'nervous', 'panic', 'scared', 'anxiety', 'stressed', 'overwhelmed']):
            return {'mood': 'anxious', 'score': -0.6, 'sentiment': sentiment}
        elif any(w in text_lower for w in ['sad', 'depressed', 'lonely', 'crying', 'unhappy', 'miserable', 'hopeless', 'grief']):
            return {'mood': 'sad', 'score': -0.5, 'sentiment': sentiment}
        elif any(w in text_lower for w in ['happy', 'joy', 'excited', 'great', 'wonderful', 'fantastic', 'amazing', 'good']):
            return {'mood': 'happy', 'score': 0.7, 'sentiment': sentiment}
        elif any(w in text_lower for w in ['angry', 'mad', 'frustrated', 'annoyed', 'rage', 'furious']):
            return {'mood': 'angry', 'score': -0.4, 'sentiment': sentiment}
        elif any(w in text_lower for w in ['tired', 'exhausted', 'drained', 'fatigued', 'burnout']):
            return {'mood': 'tired', 'score': -0.2, 'sentiment': sentiment}
        elif any(w in text_lower for w in ['hopeful', 'optimistic', 'encouraged', 'positive']):
            return {'mood': 'hopeful', 'score': 0.5, 'sentiment': sentiment}
        else:
            # Use sentiment analysis for neutral messages
            if sentiment > 0.3:
                return {'mood': 'positive', 'score': sentiment, 'sentiment': sentiment}
            elif sentiment < -0.3:
                return {'mood': 'negative', 'score': sentiment, 'sentiment': sentiment}
            else:
                return {'mood': 'neutral', 'score': sentiment, 'sentiment': sentiment}

analyzer = MoodAnalyzer()

# Detailed responses based on mood
responses = {
    'anxious': [
        "I hear your anxiety. Take a deep breath with me. You're safe right now. Would you like to try a grounding exercise?",
        "It's okay to feel anxious. Let's focus on the present moment. What's one thing you can see right now?",
        "Anxiety can be overwhelming. Remember to breathe. In through your nose, out through your mouth. I'm here with you."
    ],
    'sad': [
        "I'm sorry you're feeling down. Your feelings are valid. Would you like to talk more about what's bothering you?",
        "It's okay to not be okay. I'm here to listen without judgment. What's been on your mind?",
        "Sadness is a natural emotion. Remember that this feeling will pass. I'm here to support you through it."
    ],
    'happy': [
        "That's wonderful to hear! I'm glad you're feeling positive. What's contributing to this good feeling?",
        "Your happiness brightens my day! Celebrate these good moments - you deserve them.",
        "I love hearing that you're happy! Keep holding onto these positive feelings."
    ],
    'angry': [
        "It's completely normal to feel angry sometimes. Let's take a moment to breathe. Would you like to talk about what's frustrating you?",
        "I hear your frustration. Anger is a signal that something needs attention. I'm here to help you process it."
    ],
    'tired': [
        "It sounds like you might need some rest. Remember to take care of yourself - you deserve it. Self-care is important.",
        "Listen to your body. If you're tired, it's okay to take a break. Your well-being matters most."
    ],
    'hopeful': [
        "Hope is a beautiful thing. Hold onto that positive feeling. Better days are ahead!",
        "I'm glad you're feeling hopeful. That optimism will carry you through challenges."
    ],
    'positive': [
        "That's great to hear! Keep that positive energy flowing. What else is going well?",
        "Positivity is contagious! I'm happy you're feeling good today."
    ],
    'negative': [
        "I hear that you're going through a tough time. Remember that you're not alone. Would you like to talk about it?",
        "Difficult feelings are part of being human. I'm here to support you through this."
    ],
    'neutral': [
        "Thank you for sharing. I'm here to listen. How can I support you today?",
        "I appreciate you reaching out. What's on your mind today?",
        "Thanks for checking in. How are you really feeling? I'm here to listen."
    ]
}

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
        
        # Crisis detection with more keywords
        crisis_keywords = ['suicide', 'kill myself', 'hurt myself', 'end my life', 'want to die', 
                          'self harm', 'no reason to live', 'emergency', 'crisis', '988']
        
        if any(keyword in message.lower() for keyword in crisis_keywords):
            return jsonify({
                'response': '⚠️ YOUR SAFETY IS IMPORTANT ⚠️\n\nPlease reach out for immediate support:\n\n📞 988 Suicide & Crisis Lifeline: Call or text 988 (24/7)\n💬 Crisis Text Line: Text HOME to 741741\n\nYou are not alone. Help is available right now. You matter.',
                'is_crisis': True,
                'mood_analysis': {'mood': 'crisis', 'score': -1.0}
            })
        
        # Analyze mood
        mood_data = analyzer.analyze(message)
        mood = mood_data['mood']
        
        # Get random response for the detected mood
        possible_responses = responses.get(mood, responses['neutral'])
        response = random.choice(possible_responses)
        
        # Add supportive ending
        endings = [" 💙", " 🌟", " 💪", " 🌈", " 🫂"]
        response += random.choice(endings)
        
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
            {'name': '988 Suicide & Crisis Lifeline', 'phone': '988', 'description': '24/7 free, confidential support'},
            {'name': 'Crisis Text Line', 'phone': 'Text HOME to 741741', 'description': '24/7 crisis counseling via text'},
            {'name': 'NAMI Helpline', 'phone': '1-800-950-6264', 'description': 'Mental health information and referral'},
            {'name': 'SAMHSA National Helpline', 'phone': '1-800-662-4357', 'description': 'Treatment referral and information'}
        ]
    })

if __name__ == '__main__':
    print('=' * 60)
    print('🧠 MindMate Mental Health Companion - ENHANCED VERSION')
    print('=' * 60)
    print('✅ Server running on: http://localhost:5000')
    print('📱 Open this link in your browser to start chatting')
    print('💬 Try different messages to see mood detection in action!')
    print('=' * 60)
    app.run(debug=True, port=5000)
