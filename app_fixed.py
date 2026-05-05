from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import random

app = Flask(__name__, static_folder='frontend')
CORS(app)

# Simple keyword matching for better responses
def get_response(message):
    message = message.lower()
    
    # Check for anger first
    if 'angry' in message or 'mad' in message or 'frustrated' in message:
        if 'fix' in message or 'how' in message or 'stop' in message:
            return "Here are some ways to manage anger:\n\n• Take 5 deep breaths before responding\n• Step away from the situation for 5-10 minutes\n• Write down what's bothering you\n• Go for a quick walk\n• Count to 10 slowly\n\nTry one of these and see if it helps! 💙"
        else:
            return "I hear that you're feeling angry. That's completely valid. Would you like some tips on how to manage your anger? Just ask me 'how can I fix my anger' and I'll share some techniques! 💪"
    
    # Anxiety responses
    elif 'anxious' in message or 'nervous' in message or 'worried' in message or 'stress' in message:
        if 'fix' in message or 'how' in message or 'stop' in message:
            return "Here are some anxiety relief techniques:\n\n• Try the 4-7-8 breathing: Inhale 4 sec, hold 7 sec, exhale 8 sec\n• Name 5 things you can see, 4 you can touch, 3 you can hear\n• Listen to calming music\n• Drink a glass of water slowly\n\nThese can help ground you in the moment. Try one now! 🌿"
        else:
            return "I hear your anxiety. Would you like me to share some breathing exercises or grounding techniques that can help? Just ask 'how can I calm my anxiety' 💙"
    
    # Sadness responses
    elif 'sad' in message or 'depressed' in message or 'lonely' in message or 'unhappy' in message:
        if 'fix' in message or 'how' in message:
            return "When feeling sad, try:\n\n• Reach out to a friend or family member\n• Watch your favorite comforting movie\n• Listen to uplifting music\n• Go outside for fresh air\n• Write down 3 things you're grateful for\n\nRemember: This feeling will pass. You're not alone. 💙"
        else:
            return "I'm sorry you're feeling this way. Your feelings are valid. Would you like some suggestions that might help lift your mood? Just ask me 'how can I feel better' 🌈"
    
    # Tiredness responses
    elif 'tired' in message or 'exhausted' in message:
        return "Your body is telling you to rest! Try:\n\n• Take a 15-20 minute power nap\n• Step away from screens for 30 minutes\n• Drink some water\n• Stretch your body\n\nSelf-care isn't selfish - you deserve rest! 💤"
    
    # Happy responses
    elif 'happy' in message or 'joy' in message or 'excited' in message or 'great' in message:
        happy_responses = [
            "That's wonderful to hear! What's making you feel happy today? 🎉",
            "I love your positive energy! Keep holding onto those good feelings! 🌟",
            "Your happiness brightens my day! Tell me more about what's going well! 💙",
            "So glad you're feeling good! You deserve these happy moments! ✨"
        ]
        return random.choice(happy_responses)
    
    # Greetings
    elif message in ['hi', 'hello', 'hey', 'how are you', 'how are u']:
        greetings = [
            "Hello! I'm here for you. How are you feeling today? 💙",
            "Hi there! Thanks for checking in. How can I support you today? 🌟",
            "Hey! Remember - you're not alone. How are you doing? 💪"
        ]
        return random.choice(greetings)
    
    # Default response
    else:
        default_responses = [
            "Thanks for sharing. How are you feeling right now?",
            "I appreciate you talking to me. What's on your mind?",
            "Tell me more about how you're feeling today.",
            "I'm here to listen. What would you like to talk about?"
        ]
        return random.choice(default_responses) + " 💙"

@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('frontend', path)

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
                'is_crisis': True
            })
        
        # Get response
        response = get_response(message)
        
        return jsonify({
            'response': response,
            'is_crisis': False
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print('=' * 50)
    print('🧠 MindMate - Fixed Version')
    print('📍 http://localhost:5000')
    print('=' * 50)
    app.run(debug=True, port=5000)
