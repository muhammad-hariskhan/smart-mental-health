import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import random

# Conversation memory
conversation_memory = {}
user_mood = {'mood': 'neutral', 'score': 0}
waiting_for_pain_location = {}
waiting_for_weather_detail = {}

def get_response(message, user_id='default'):
    global user_mood, waiting_for_pain_location, waiting_for_weather_detail
    
    msg = message.lower()
    
    # Get last conversation context
    last_context = conversation_memory.get(user_id, {})
    last_topic = last_context.get('last_topic', None)
    last_emotion = last_context.get('last_emotion', None)
    
    # Check if this is a follow-up seeking help
    is_help_request = any(word in msg for word in ['fix', 'help', 'yes', 'please', 'tell me', 'how', 'what can i do'])
    
    # Check if we're waiting for pain location
    if waiting_for_pain_location.get(user_id, False):
        waiting_for_pain_location[user_id] = False
        return get_pain_treatment(message, user_id)
    
    # Check if we're waiting for weather details
    if waiting_for_weather_detail.get(user_id, False):
        waiting_for_weather_detail[user_id] = False
        return get_weather_advice(message, user_id)
    
    # Handle help requests based on last emotion
    if is_help_request and last_emotion:
        if last_emotion == 'angry':
            user_mood = {'mood': 'angry', 'score': -0.6}
            conversation_memory[user_id] = {'last_topic': 'angry', 'last_emotion': 'angry'}
            return "🔧 **Anger Management Techniques:**\n\n• Take 5 deep breaths (inhale 4 sec, hold 4, exhale 4)\n• Step away from the situation for 10 minutes\n• Write down what's bothering you then tear it up!\n• Go for a quick walk\n• Count backward from 100 slowly\n• Squeeze a stress ball or pillow\n• Listen to calming music\n\nTry one of these right now. You've got this! 💪"
        
        elif last_emotion == 'anxious':
            user_mood = {'mood': 'anxious', 'score': -0.5}
            conversation_memory[user_id] = {'last_topic': 'anxious', 'last_emotion': 'anxious'}
            return "🌿 **Anxiety Relief Techniques:**\n\n• 4-7-8 breathing: Inhale 4 sec, hold 7 sec, exhale 8 sec (repeat 5x)\n• Grounding: Name 5 things you see, 4 you feel, 3 you hear, 2 you smell, 1 you taste\n• Listen to calming music for 2 minutes\n• Drink cold water slowly\n• Progressive muscle relaxation: tense then relax each muscle group\n• Take a break from news/social media\n\nTry the breathing exercise now! 🌊"
        
        elif last_emotion == 'sad':
            user_mood = {'mood': 'sad', 'score': -0.5}
            conversation_memory[user_id] = {'last_topic': 'sad', 'last_emotion': 'sad'}
            return "💙 **Ways to Feel Better:**\n\n• Call or text a friend/family member\n• Watch your favorite comedy or funny video\n• Go outside for fresh air (5-10 minutes)\n• Listen to upbeat music\n• Write down 3 things you're grateful for\n• Do one small thing you enjoy\n• Exercise releases endorphins (even a short walk helps)\n• Be gentle with yourself - you're doing your best\n\nThis feeling will pass. You're not alone! 💙"
        
        elif last_emotion == 'stressed':
            user_mood = {'mood': 'stressed', 'score': -0.4}
            conversation_memory[user_id] = {'last_topic': 'stressed', 'last_emotion': 'stressed'}
            return "📝 **Stress Management:**\n\n• Make a to-do list and prioritize\n• Take 5 minutes to do nothing\n• Progressive muscle relaxation\n• Talk to someone you trust\n• Exercise or stretch\n• Get enough sleep\n• Limit caffeine\n\nWhat's one small thing you can do right now? 💙"
    
    # WEATHER AND SEASON CONDITIONS
    weather_keywords = ['hot', 'cold', 'winter', 'summer', 'autumn', 'fall', 'spring', 
                        'weather', 'temperature', 'humid', 'dry', 'rain', 'storm', 'snow',
                        'heat', 'cool', 'warm', 'chilly', 'freezing']
    
    if any(word in msg for word in weather_keywords):
        user_mood = {'mood': 'weather concern', 'score': -0.2}
        conversation_memory[user_id] = {'last_topic': 'weather', 'last_emotion': None}
        waiting_for_weather_detail[user_id] = True
        return get_weather_response(msg, user_id)
    
    # PHYSICAL PAIN
    elif 'pain' in msg or 'hurt' in msg or 'ache' in msg:
        user_mood = {'mood': 'physical pain', 'score': -0.4}
        conversation_memory[user_id] = {'last_topic': 'pain', 'last_emotion': None}
        waiting_for_pain_location[user_id] = True
        return "🩹 **I hear you're in pain.** 🩹\n\nWhere exactly do you feel the pain?\n\nPlease tell me the specific location (examples: head, chest, stomach, back, knee, ankle, arm, neck, tooth, etc.)\n\nI'll give you specific advice for that area! 💙"
    
    # Physical needs
    elif 'hungry' in msg or 'starving' in msg:
        user_mood = {'mood': 'hungry', 'score': -0.2}
        conversation_memory[user_id] = {'last_topic': 'hungry', 'last_emotion': None}
        return "🍎 **Hunger affects mood!** 🍎\n\nTry:\n• Eat a healthy snack (fruit, nuts, yogurt)\n• Drink water first (thirst can feel like hunger)\n• Have a balanced meal with protein and carbs\n• Don't skip meals - it affects your emotions!\n\nFood fuels feelings! What will you eat? 🍕"
    
    elif 'tired' in msg or 'exhausted' in msg or 'sleepy' in msg:
        user_mood = {'mood': 'tired', 'score': -0.3}
        conversation_memory[user_id] = {'last_topic': 'tired', 'last_emotion': None}
        return "😴 **Rest needed!** 😴\n\nTry:\n• 15-20 min power nap\n• Step away from screens for 30 min\n• Drink cold water\n• Gentle stretches\n• Go to bed 30 min earlier tonight\n\nYou deserve rest! 💤"
    
    # EMOTIONS - Store the emotion for follow-up
    elif 'angry' in msg or 'mad' in msg or 'frustrated' in msg:
        user_mood = {'mood': 'angry', 'score': -0.6}
        conversation_memory[user_id] = {'last_topic': 'angry', 'last_emotion': 'angry'}
        return "I hear your anger. 🔧\n\nWould you like anger management techniques? Just say **'fix it'** or **'help me'** and I'll share specific tips to help you calm down.\n\nRemember: Anger is normal, but we can manage it together! 💙"
    
    elif 'anxious' in msg or 'nervous' in msg or 'worried' in msg:
        user_mood = {'mood': 'anxious', 'score': -0.5}
        conversation_memory[user_id] = {'last_topic': 'anxious', 'last_emotion': 'anxious'}
        return "I hear your anxiety. 🌿\n\nWould you like calming techniques? Just say **'fix it'** or **'help me calm down'** and I'll share breathing exercises and grounding techniques.\n\nAnxiety is tough, but these techniques really help! 💙"
    
    elif 'stress' in msg:
        user_mood = {'mood': 'stressed', 'score': -0.4}
        conversation_memory[user_id] = {'last_topic': 'stressed', 'last_emotion': 'stressed'}
        return "I hear your stress. 📝\n\nWould you like stress management techniques? Just say **'fix it'** or **'help me'** and I'll share ways to reduce stress.\n\nYou've got this! 💙"
    
    elif 'sad' in msg or 'depressed' in msg or 'lonely' in msg or 'unhappy' in msg:
        user_mood = {'mood': 'sad', 'score': -0.5}
        conversation_memory[user_id] = {'last_topic': 'sad', 'last_emotion': 'sad'}
        return "I'm sorry you're feeling sad. 💙\n\nWould you like suggestions to feel better? Just say **'fix it'** or **'help me feel better'** and I'll share mood-boosting activities.\n\nYour feelings are valid, and I'm here for you! 💙"
    
    elif 'happy' in msg or 'joy' in msg or 'excited' in msg or 'great' in msg or 'good' in msg:
        user_mood = {'mood': 'happy', 'score': 0.7}
        conversation_memory[user_id] = {'last_topic': 'happy', 'last_emotion': 'happy'}
        happy_responses = [
            "🎉 That's wonderful! What's making you happy today? 🎉",
            "🌟 I love your positive energy! Keep spreading that joy! 🌟",
            "💙 Your happiness brightens my day! Tell me more about what's going well! 💙",
            "✨ You deserve these happy moments! Celebrate them! ✨"
        ]
        return random.choice(happy_responses)
    
    elif 'thank' in msg or 'thanks' in msg:
        user_mood = {'mood': 'grateful', 'score': 0.3}
        conversation_memory[user_id] = {'last_topic': 'grateful', 'last_emotion': None}
        return "You're welcome! 🌟\n\nI'm always here for you. How are you feeling now? 💙"
    
    elif msg in ['hi', 'hello', 'hey', 'how are you']:
        user_mood = {'mood': 'neutral', 'score': 0}
        conversation_memory[user_id] = {'last_topic': 'greeting', 'last_emotion': None}
        return "Hello! 👋\n\nI'm MindMate, your complete health companion. I can help with:\n\n🌡️ **Weather/Seasons** - hot, cold, winter, summer, rain, snow\n🩹 **Pain** - tell me \"I feel pain\" and I'll ask where\n😊 **Emotions** - angry, anxious, sad, happy\n🍎 **Physical needs** - hungry, tired\n\nHow are you feeling today? 💙"
    
    else:
        # If user says "fix it" or "help" without prior emotion
        if is_help_request and not last_emotion:
            return "I want to help! 💙\n\nCould you first tell me how you're feeling?\n\nExamples:\n• \"I feel angry\"\n• \"I feel anxious\"\n• \"I feel sad\"\n• \"I feel stressed\"\n\nThen I can give you specific techniques to help! 🫂"
        
        return "Thanks for sharing. 💙\n\nHow are you feeling? You can tell me about:\n• Weather (hot, cold, winter, summer)\n• Pain (head, chest, stomach, etc.)\n• Emotions (angry, anxious, sad, happy)\n• Physical needs (hungry, tired)\n\nI'm here to listen and help! 🫂"

def get_weather_response(msg, user_id='default'):
    msg_lower = msg.lower()
    
    if 'hot' in msg_lower or 'heat' in msg_lower or 'summer' in msg_lower:
        return "☀️ **Hot Weather / Summer Health Tips** ☀️\n\n**Effects:** Dehydration, heat exhaustion, fatigue, irritability, sleep issues\n\n**Solutions:**\n• Drink 8-10 glasses of water daily (more if sweating)\n• Stay indoors during peak heat (11 AM - 4 PM)\n• Wear light, loose, light-colored clothing\n• Use fans or air conditioning\n• Eat water-rich foods (watermelon, cucumber, oranges)\n• Take cool showers\n\n⚠️ **Heat exhaustion signs:** Heavy sweating, weakness, dizziness, nausea\n🚨 **Heat stroke signs (emergency!):** Confusion, no sweating, fainting - call 911!\n\nStay cool and hydrated! 🧊"
    
    elif 'cold' in msg_lower or 'freezing' in msg_lower or 'winter' in msg_lower:
        return "❄️ **Cold Weather / Winter Health Tips** ❄️\n\n**Effects:** Dry skin, joint stiffness, colds/flu, seasonal depression, low vitamin D\n\n**Solutions:**\n• Layer clothing to trap body heat\n• Cover extremities (hat, gloves, warm socks)\n• Stay dry - wet clothing increases heat loss\n• Use humidifier indoors for dry air\n• Take Vitamin D supplements\n• Keep moving to generate body heat\n• Drink warm beverages (tea, soup)\n\n⚠️ **Hypothermia signs:** Shivering, confusion, slurred speech - seek warmth immediately!\n\nStay warm and cozy! 🔥"
    
    elif 'rain' in msg_lower or 'storm' in msg_lower:
        return "🌧️ **Rainy / Stormy Weather Tips** 🌧️\n\n**Effects:** Joint pain, mood changes, fatigue, headaches\n\n**Solutions:**\n• Stay indoors during storms\n• Use warm compresses for joint pain\n• Bright lighting indoors for mood\n• Listen to calming music\n• Practice indoor exercises/stretches\n\n☔ **Safety:** Avoid flooded areas, stay away from downed power lines\n\nStay safe and dry! ☂️"
    
    elif 'spring' in msg_lower:
        return "🌸 **Spring Health Tips** 🌸\n\n**Effects:** Seasonal allergies (pollen), more energy, weather changes\n\n**Solutions:**\n• Antihistamines for pollen allergies\n• Shower after being outside\n• Keep windows closed on high pollen days\n• HEPA air purifiers indoors\n• Gradual increase in outdoor activity\n• Wear sunscreen (UV rays stronger in spring)\n\nWelcome the new season! 🌷"
    
    elif 'autumn' in msg_lower or 'fall' in msg_lower:
        return "🍂 **Autumn / Fall Health Tips** 🍂\n\n**Effects:** Seasonal allergies, colder weather aches, less sunlight\n\n**Solutions:**\n• Allergy meds for ragweed/mold\n• Vitamin D supplements\n• Get flu shot\n• Layer clothing for changing temperatures\n• Indoor exercise as days get shorter\n\nEnjoy the colorful season! 🍁"
    
    else:
        return "🌤️ **Weather & Your Health** 🌤️\n\nPlease tell me more about the weather:\n• Hot / Summer\n• Cold / Winter\n• Rain / Storm\n• Spring / Fall\n\nI'll give you specific health tips! 💙"

def get_pain_treatment(location, user_id='default'):
    global user_mood
    location_lower = location.lower()
    
    pain_treatments = {
        'head': "🤕 **Head Pain/Tension** 🤕\n\n• Rest in a dark, quiet room\n• Apply cold or warm compress\n• Stay hydrated\n• Gentle neck stretches\n• Limit screen time\n\n⚠️ See a doctor if: Severe, persistent, or with fever",
        
        'chest': "💔 **Chest Pain - IMPORTANT!** 💔\n\n⚠️ **Seek immediate medical attention (call 911) if:**\n• Severe or crushing pain\n• Shortness of breath\n• Pain spreading to arm/jaw\n• Dizziness or nausea\n\n**For mild/muscular chest pain:**\n• Rest\n• Apply warm compress\n• Deep breathing\n\nYour health is the priority! 🚨",
        
        'stomach': "🍽️ **Stomach Pain** 🍽️\n\n• Rest and avoid heavy meals\n• Drink clear fluids\n• Apply warm compress\n• Try BRAT diet (bananas, rice, applesauce, toast)\n• Ginger tea for nausea\n\n⚠️ See a doctor if: Severe pain, blood, persistent vomiting",
        
        'back': "💪 **Back Pain** 💪\n\n• Rest on firm surface\n• Apply heat or ice\n• Gentle stretching\n• Maintain good posture\n\n⚠️ See a doctor if: Pain down legs, numbness, loss of bladder control",
        
        'knee': "🦵 **Knee Pain** 🦵\n\n**RICE Method:**\n• **R**est\n• **I**ce (15-20 min)\n• **C**ompression if swollen\n• **E**levation\n\n⚠️ See a doctor if: Can't bear weight, severe swelling",
        
        'ankle': "🦶 **Ankle Pain** 🦶\n\n**RICE Method:**\n• **R**est\n• **I**ce (15-20 min)\n• **C**ompression wrap\n• **E**levation above heart\n\nProtect that ankle! 💙",
        
        'tooth': "🦷 **Tooth Pain** 🦷\n\n• Rinse with warm salt water\n• Apply cold compress to cheek\n• Over-the-counter pain relief\n• Avoid hot/cold/sweet foods\n\n⚠️ **See a dentist ASAP!** 🦷",
        
        'neck': "🦒 **Neck Pain** 🦒\n\n• Gentle neck stretches\n• Apply heat\n• Good posture\n• Supportive pillow\n\nStretch gently! 💙"
    }
    
    for key in pain_treatments:
        if key in location_lower:
            user_mood = {'mood': f'{key} pain', 'score': -0.4}
            return pain_treatments[key]
    
    user_mood = {'mood': 'pain', 'score': -0.4}
    return f"🩹 **Pain in your {location}** 🩹\n\nGeneral advice:\n• Rest the area\n• Apply ice for 15-20 minutes\n• Over-the-counter pain relief if appropriate\n• See a doctor if severe or persistent\n\nTake care! 💙"

class MindMateHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML.encode())
        elif self.path == '/mood':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(user_mood).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        if self.path == '/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode())
            message = data.get('message', '')
            response = get_response(message)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'response': response, 'is_crisis': False, 'mood': user_mood}).encode())
        else:
            self.send_response(404)
            self.end_headers()

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>MindMate - Complete Health Companion</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            width: 100%;
            max-width: 700px;
            height: 90vh;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            text-align: center;
        }
        .header h1 { font-size: 24px; margin-bottom: 3px; }
        .header p { font-size: 11px; opacity: 0.9; }
        .mood-bar {
            background: #f7f7f7;
            padding: 10px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #e0e0e0;
        }
        .mood-label { font-weight: 600; color: #555; font-size: 13px; }
        .mood-value {
            font-weight: 700;
            color: #667eea;
            padding: 4px 12px;
            background: #e8eaff;
            border-radius: 20px;
            font-size: 13px;
        }
        .messages {
            flex: 1;
            overflow-y: auto;
            padding: 15px;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .message {
            display: flex;
            gap: 8px;
        }
        .user { justify-content: flex-end; }
        .user .bubble {
            background: #667eea;
            color: white;
            border-radius: 18px 18px 5px 18px;
        }
        .assistant .bubble {
            background: #f0f0f0;
            color: #333;
            border-radius: 18px 18px 18px 5px;
        }
        .bubble {
            max-width: 80%;
            padding: 10px 14px;
            white-space: pre-line;
            font-size: 13px;
            line-height: 1.5;
        }
        .input-area {
            padding: 15px;
            border-top: 1px solid #e0e0e0;
            display: flex;
            gap: 8px;
            background: white;
        }
        input {
            flex: 1;
            padding: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 14px;
        }
        input:focus { outline: none; border-color: #667eea; }
        button {
            padding: 10px 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: bold;
        }
        button:hover { transform: translateY(-1px); }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: #f1f1f1; }
        ::-webkit-scrollbar-thumb { background: #667eea; border-radius: 3px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧠 MindMate</h1>
            <p>Weather · Pain · Emotions · Physical Needs</p>
        </div>
        <div class="mood-bar">
            <span class="mood-label">Current Status:</span>
            <span class="mood-value" id="moodValue">Neutral</span>
        </div>
        <div class="messages" id="messages">
            <div class="message assistant">
                <div class="bubble">Hello! I'm MindMate 💙\n\nSay **"I feel anxious"** then **"fix it"** to see how it works!\n\n🌡️ Weather • 🩹 Pain • 😊 Emotions • 🍎 Physical needs\n\nHow are you feeling today?</div>
            </div>
        </div>
        <div class="input-area">
            <input type="text" id="input" placeholder="Type your message..." onkeypress="if(event.key==='Enter') send()">
            <button onclick="send()">Send</button>
        </div>
    </div>
    <script>
        const messagesDiv = document.getElementById('messages');
        const input = document.getElementById('input');
        const moodValue = document.getElementById('moodValue');
        
        async function send() {
            const message = input.value.trim();
            if (!message) return;
            addMessage(message, 'user');
            input.value = '';
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({message: message})
                });
                const data = await response.json();
                addMessage(data.response, 'assistant');
                if (data.mood) {
                    let moodText = data.mood.mood || 'neutral';
                    moodValue.textContent = moodText.charAt(0).toUpperCase() + moodText.slice(1);
                }
            } catch(error) {
                addMessage('Error connecting.', 'assistant');
            }
        }
        
        function addMessage(text, sender) {
            const div = document.createElement('div');
            div.className = `message ${sender}`;
            div.innerHTML = `<div class="bubble">${text.replace(/\\n/g, '<br>')}</div>`;
            messagesDiv.appendChild(div);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    print('=' * 55)
    print('🧠 MindMate - Fixed Version')
    print('📍 http://localhost:5000')
    print('=' * 55)
    print('TEST THIS SEQUENCE:')
    print('1. Type: "I feel anxious"')
    print('2. Type: "fix it"')
    print('Should get anxiety relief tips!')
    print('=' * 55)
    server = HTTPServer(('localhost', 5000), MindMateHandler)
    server.serve_forever()
