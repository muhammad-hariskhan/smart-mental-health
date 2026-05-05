from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import random
import os

app = Flask(__name__, static_folder='frontend')
app.secret_key = 'your-secret-key-here'
CORS(app)

conversation_memory = {}

def get_response(message, user_id='default'):
    msg = message.lower()
    
    # Get memory
    last_topic = conversation_memory.get(user_id, {}).get('last_topic', None)
    is_follow_up = any(word in msg for word in ['fix', 'help', 'stop', 'handle', 'deal', 'do about', 'can i']) and last_topic
    
    # HUNGER - Physical need
    if 'hungry' in msg or 'starving' in msg:
        conversation_memory[user_id] = {'last_topic': 'hungry', 'last_message': msg}
        return "🍎 **Hunger can affect your mood!** 🍎\n\nBeing hungry can make you feel irritable, anxious, or tired. Try:\n\n• Eat a healthy snack (fruit, nuts, yogurt)\n• Drink a glass of water first (sometimes thirst feels like hunger)\n• Have a balanced meal with protein and carbs\n\nYour body needs fuel! How you eat affects how you feel. What will you eat? 🍕"
    
    # TIREDNESS - Physical need
    elif 'tired' in msg or 'exhausted' in msg or 'sleepy' in msg:
        conversation_memory[user_id] = {'last_topic': 'tired', 'last_message': msg}
        return "😴 **Rest & Recharge** 😴\n\nFatigue affects your mood significantly. Try:\n\n• Take a 15-20 minute power nap\n• Step away from screens for 30 minutes\n• Drink a glass of cold water\n• Do gentle stretches\n• Go to bed 30 minutes earlier tonight\n\nYour body needs rest. You deserve a break! 💤"
    
    # THIRST/DEHYDRATION
    elif 'thirsty' in msg or 'dehydrated' in msg:
        conversation_memory[user_id] = {'last_topic': 'thirsty', 'last_message': msg}
        return "💧 **Hydration Alert!** 💧\n\nEven mild dehydration can cause:\n• Headaches\n• Fatigue\n• Irritability\n• Difficulty concentrating\n\nDrink a glass of water right now! Your brain and body need it. 🚰"
    
    # ANGER
    elif 'angry' in msg or 'mad' in msg or 'frustrated' in msg or is_follow_up and last_topic == 'angry':
        conversation_memory[user_id] = {'last_topic': 'angry', 'last_message': msg}
        if is_follow_up or any(word in msg for word in ['fix', 'how', 'what', 'help', 'yes']):
            return "🔧 **Anger Management Tips:**\n\n• Take 5 deep breaths (inhale 4 sec, hold 4, exhale 4)\n• Step away from the situation for 10 minutes\n• Write down what's bothering you (then tear it up!)\n• Go for a quick walk\n• Count backward from 100\n\nTry one right now. You've got this! 💪"
        else:
            return "I hear your anger. Would you like anger management techniques? Just say 'yes' or ask 'how to fix it' 🔧"
    
    # ANXIETY
    elif 'anxious' in msg or 'nervous' in msg or 'worried' in msg or 'stress' in msg or (is_follow_up and last_topic == 'anxious'):
        conversation_memory[user_id] = {'last_topic': 'anxious', 'last_message': msg}
        if is_follow_up or any(word in msg for word in ['fix', 'how', 'calm', 'help', 'yes']):
            return "🌿 **Anxiety Relief Techniques:**\n\n• 4-7-8 Breathing: Inhale 4 sec, hold 7 sec, exhale 8 sec\n• Grounding: Name 5 things you see, 4 you feel, 3 you hear\n• Listen to calming music for 2 minutes\n• Drink cold water slowly\n\nTry the breathing exercise now! 🌊"
        else:
            return "I hear your anxiety. Would you like calming techniques? Just say 'yes' or 'how to calm down' 🌿"
    
    # SADNESS
    elif 'sad' in msg or 'depressed' in msg or 'lonely' in msg or 'unhappy' in msg or (is_follow_up and last_topic == 'sad'):
        conversation_memory[user_id] = {'last_topic': 'sad', 'last_message': msg}
        if is_follow_up or any(word in msg for word in ['fix', 'how', 'better', 'help', 'yes']):
            return "💙 **Mood-Boosting Suggestions:**\n\n• Reach out to a friend or family member\n• Watch your favorite comedy or uplifting movie\n• Listen to upbeat music\n• Go outside for fresh air (5-10 minutes)\n• Write down 3 things you're grateful for\n\nThis feeling will pass. You're not alone. 💙"
        else:
            return "I'm sorry you're feeling this way. Would you like suggestions to feel better? Just say 'yes' or 'how to feel better' 💙"
    
    # HAPPY
    elif 'happy' in msg or 'joy' in msg or 'excited' in msg or 'great' in msg:
        conversation_memory[user_id] = {'last_topic': 'happy', 'last_message': msg}
        happy_responses = [
            "🎉 That's wonderful! What's making you happy today? 🎉",
            "🌟 I love your positive energy! Keep shining! 🌟",
            "💙 Your happiness brightens my day! Tell me more! 💙",
            "✨ You deserve these happy moments! ✨"
        ]
        return random.choice(happy_responses)
    
    # GRATEFUL/THANK YOU
    elif 'thank' in msg or 'thanks' in msg or 'grateful' in msg:
        return "You're welcome! 🌟 I'm glad I could help. Remember, taking care of your emotional health is important. How are you feeling now? 💙"
    
    # GREETINGS
    elif msg in ['hi', 'hello', 'hey', 'how are you', 'how are u']:
        conversation_memory[user_id] = {'last_topic': 'greeting', 'last_message': msg}
        return "Hello! 👋 I'm here for you. Tell me how you're feeling - angry, anxious, sad, happy, tired, or even hungry! Your feelings matter. 💙"
    
    # PHYSICAL NEEDS
    elif any(word in msg for word in ['eat', 'food', 'meal', 'snack']):
        return "🥗 Taking care of your body helps your mind! Eating regular, balanced meals can improve your mood. What healthy food do you enjoy? 🍎"
    
    # DEFAULT - with helpful suggestions
    else:
        # If it's a simple reply like 'ok', 'nice', 'cool'
        if msg in ['ok', 'okay', 'nice', 'cool', 'good', 'fine']:
            return "Glad to hear that! 😊 Remember, I'm here whenever you want to talk about your feelings or anything on your mind. 💙"
        
        # Don't repeat the same response
        last_response = conversation_memory.get(user_id, {}).get('last_response', '')
        
        default_responses = [
            "Thanks for sharing. How are you feeling emotionally right now? (Angry, anxious, sad, happy, tired?) 💙",
            "I'm here to listen. Could you tell me how you're feeling? Your emotions matter. 💙",
            "Let me know how you're feeling, and I can offer specific help. 💙",
            "How are you doing? You can tell me about any emotions or even physical needs like hunger or tiredness. 💙"
        ]
        
        # Avoid repeating the same response
        response = random.choice([r for r in default_responses if r != last_response])
        conversation_memory[user_id]['last_response'] = response
        
        return response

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
    print('🧠 MindMate - Enhanced with Physical Needs')
    print('📍 http://localhost:5000')
    print('💡 Try: "I feel hungry", "I feel angry", "I feel anxious"')
    print('=' * 50)
    app.run(debug=True, port=5000)
