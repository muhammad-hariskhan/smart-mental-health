from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
import random
import os

app = Flask(__name__, static_folder='frontend')
app.secret_key = 'your-secret-key-here'
CORS(app)

# Store recent conversations (simple in-memory storage)
conversation_memory = {}

def get_response(message, user_id='default'):
    msg = message.lower()
    
    # Get last user message from memory
    last_topic = conversation_memory.get(user_id, {}).get('last_topic', None)
    last_message = conversation_memory.get(user_id, {}).get('last_message', '')
    
    # Check if this is a follow-up question about a previous emotion
    is_follow_up = any(word in msg for word in ['fix', 'help', 'stop', 'handle', 'deal', 'do about', 'can i']) and last_topic
    
    # ANGER - with memory
    if 'angry' in msg or 'mad' in msg or 'frustrated' in msg or is_follow_up and last_topic == 'angry':
        conversation_memory[user_id] = {'last_topic': 'angry', 'last_message': msg}
        
        if is_follow_up or 'fix' in msg or 'how' in msg or 'what' in msg:
            return "🔧 **Anger Management Tips:**\n\n• Take 5 deep breaths (inhale 4 sec, hold 4, exhale 4)\n• Step away from the situation for 10 minutes\n• Write down what's bothering you\n• Go for a quick walk\n• Count backward from 100\n\nTry one of these right now. Which one will you try? 💙"
        else:
            return "I hear that you're feeling angry. That's completely valid. Would you like me to share some anger management techniques? Just ask me 'how can I fix it' or 'what can I do' 🔧"
    
    # ANXIETY - with memory
    elif 'anxious' in msg or 'nervous' in msg or 'worried' in msg or 'stress' in msg or (is_follow_up and last_topic == 'anxious'):
        conversation_memory[user_id] = {'last_topic': 'anxious', 'last_message': msg}
        
        if is_follow_up or 'fix' in msg or 'how' in msg or 'calm' in msg:
            return "🌿 **Anxiety Relief Techniques:**\n\n• 4-7-8 Breathing: Inhale 4 sec, hold 7 sec, exhale 8 sec\n• Grounding: Name 5 things you see, 4 you feel, 3 you hear\n• Listen to calming music for 2 minutes\n• Drink a cold glass of water slowly\n\nThese can help reduce anxiety instantly. Try the breathing exercise now! 🌿"
        else:
            return "I hear your anxiety. Would you like me to share some breathing exercises or grounding techniques? Just ask 'how can I calm down' 🌿"
    
    # SADNESS - with memory
    elif 'sad' in msg or 'depressed' in msg or 'lonely' in msg or 'unhappy' in msg or (is_follow_up and last_topic == 'sad'):
        conversation_memory[user_id] = {'last_topic': 'sad', 'last_message': msg}
        
        if is_follow_up or 'fix' in msg or 'how' in msg or 'better' in msg:
            return "💙 **Mood-Boosting Suggestions:**\n\n• Reach out to a friend or family member\n• Watch your favorite comedy or uplifting movie\n• Listen to upbeat music\n• Go outside for fresh air (5-10 minutes)\n• Write down 3 things you're grateful for\n\nRemember: This feeling will pass. You're not alone. 💙"
        else:
            return "I'm sorry you're feeling this way. Your feelings are valid. Would you like some suggestions that might help lift your mood? Just ask me 'how can I feel better' 💙"
    
    # TIREDNESS
    elif 'tired' in msg or 'exhausted' in msg:
        conversation_memory[user_id] = {'last_topic': 'tired', 'last_message': msg}
        return "😴 **Rest & Recharge:**\n\n• Take a 15-20 minute power nap\n• Step away from screens for 30 minutes\n• Drink a glass of water\n• Do gentle stretches\n• Have a healthy snack\n\nYour body needs rest. Take a break now! 😴"
    
    # HAPPY
    elif 'happy' in msg or 'joy' in msg or 'excited' in msg or 'great' in msg:
        conversation_memory[user_id] = {'last_topic': 'happy', 'last_message': msg}
        happy_responses = [
            "🎉 That's wonderful to hear! What's making you feel happy today? 🎉",
            "🌟 I love your positive energy! Keep holding onto those good feelings! 🌟",
            "💙 Your happiness brightens my day! Tell me more about what's going well! 💙",
            "✨ So glad you're feeling good! You deserve these happy moments! ✨"
        ]
        return random.choice(happy_responses)
    
    # GREETINGS
    elif msg in ['hi', 'hello', 'hey', 'how are you', 'how are u']:
        conversation_memory[user_id] = {'last_topic': 'greeting', 'last_message': msg}
        return "Hello! I'm here for you. How are you feeling today? You can tell me if you're angry, anxious, sad, happy, or anything else. I'm here to listen and help. 💙"
    
    # DEFAULT
    else:
        # If it's a follow-up without clear emotion, check memory
        if is_follow_up and last_topic:
            # Respond based on last topic
            if last_topic == 'angry':
                return "🔧 To manage your anger, try:\n\n• Deep breathing: Inhale for 4 seconds, hold for 4, exhale for 4\n• Take a 5-minute break from the situation\n• Write down what's bothering you\n• Count backward from 100\n\nWant more specific tips? 💙"
            elif last_topic == 'anxious':
                return "🌿 To calm anxiety, try:\n\n• The 4-7-8 breathing exercise\n• Name 5 things you can see right now\n• Listen to calming music\n• Drink water slowly\n\nWhich one will you try? 🌿"
            elif last_topic == 'sad':
                return "💙 To feel better, try:\n\n• Call or text a friend\n• Watch something funny\n• Go for a short walk\n• Listen to uplifting music\n\nYou've got this! 💙"
            else:
                return "Thanks for asking. Could you tell me how you're feeling first? (angry, anxious, sad, etc.) Then I can give you specific help. 💙"
        
        # Generic response
        default_responses = [
            "Thanks for sharing. How are you feeling right now? (e.g., angry, anxious, sad, happy) 💙",
            "I'm here to listen. Could you tell me how you're feeling? 💙",
            "Let me know how you're feeling, and I can offer specific help. 💙"
        ]
        return random.choice(default_responses)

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
        user_id = data.get('session_id', 'default')
        
        # Crisis check
        crisis_words = ['suicide', 'kill myself', 'hurt myself', 'end my life', 'want to die', 'self harm', '988']
        if any(word in message.lower() for word in crisis_words):
            return jsonify({
                'response': '⚠️ **YOUR SAFETY IS THE PRIORITY** ⚠️\n\nPlease reach out immediately:\n\n📞 **988 Suicide & Crisis Lifeline**: Call or text 988 (24/7)\n💬 **Crisis Text Line**: Text HOME to 741741\n\nYou are not alone. Help is available right now. **You matter.**',
                'is_crisis': True
            })
        
        # Get response with memory
        response = get_response(message, user_id)
        
        return jsonify({
            'response': response,
            'is_crisis': False
        })
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print('=' * 50)
    print('🧠 MindMate - With Conversation Memory')
    print('📍 http://localhost:5000')
    print('💡 Try: "I feel angry" then "how can I fix it"')
    print('=' * 50)
    app.run(debug=True, port=5000)
