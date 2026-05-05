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
    last_emotion = last_context.get('last_emotion', None)
    
    # Check if this is a follow-up seeking help
    is_help_request = any(word in msg for word in ['fix', 'help', 'yes', 'please', 'tell me', 'how', 'what can i do', 'tips', 'advice'])
    
    # Check if we're waiting for pain location
    if waiting_for_pain_location.get(user_id, False):
        waiting_for_pain_location[user_id] = False
        return get_pain_treatment(message, user_id)
    
    # Check if we're waiting for weather details
    if waiting_for_weather_detail.get(user_id, False):
        waiting_for_weather_detail[user_id] = False
        return get_weather_response(message, user_id)
    
    # Handle help requests based on last emotion
    if is_help_request and last_emotion:
        if last_emotion == 'angry':
            user_mood = {'mood': 'Angry', 'score': -0.6}
            conversation_memory[user_id] = {'last_emotion': 'angry'}
            return format_response("ANGER MANAGEMENT", [
                "🌬️ Take 5 deep breaths (inhale 4 sec, hold 4, exhale 4)",
                "🚶 Step away from the situation for 10 minutes",
                "✍️ Write down what's bothering you then tear it up!",
                "🚶‍♂️ Go for a quick walk",
                "🔢 Count backward from 100 slowly",
                "💪 Squeeze a stress ball or pillow",
                "🎵 Listen to calming music"
            ])
        
        elif last_emotion == 'anxious':
            user_mood = {'mood': 'Anxious', 'score': -0.5}
            conversation_memory[user_id] = {'last_emotion': 'anxious'}
            return format_response("ANXIETY RELIEF", [
                "🌬️ 4-7-8 breathing: Inhale 4 sec, hold 7 sec, exhale 8 sec (repeat 5x)",
                "👁️ Grounding: Name 5 things you see, 4 you feel, 3 you hear, 2 you smell, 1 you taste",
                "🎵 Listen to calming music for 2 minutes",
                "💧 Drink cold water slowly",
                "💪 Progressive muscle relaxation",
                "📱 Take a break from news/social media"
            ])
        
        elif last_emotion == 'sad':
            user_mood = {'mood': 'Sad', 'score': -0.5}
            conversation_memory[user_id] = {'last_emotion': 'sad'}
            return format_response("MOOD BOOSTERS", [
                "📞 Call or text a friend/family member",
                "🎬 Watch your favorite comedy or funny video",
                "🌞 Go outside for fresh air (5-10 minutes)",
                "🎵 Listen to upbeat music",
                "🙏 Write down 3 things you're grateful for",
                "🎨 Do one small thing you enjoy",
                "🏃‍♂️ Exercise releases endorphins (even a short walk helps)"
            ])
        
        elif last_emotion == 'stressed':
            user_mood = {'mood': 'Stressed', 'score': -0.4}
            conversation_memory[user_id] = {'last_emotion': 'stressed'}
            return format_response("STRESS MANAGEMENT", [
                "📝 Make a to-do list and prioritize",
                "🧘 Take 5 minutes to do nothing",
                "💪 Progressive muscle relaxation",
                "💬 Talk to someone you trust",
                "🏃‍♂️ Exercise or stretch",
                "😴 Get enough sleep",
                "☕ Limit caffeine"
            ])
    
    # MENU / HELP
    if msg in ['menu', 'help', 'what can you do', 'commands', '/help']:
        user_mood = {'mood': 'Neutral', 'score': 0}
        return format_response("MINDMATE - COMPLETE HEALTH COMPANION", [
            "😊 **EMOTIONS**",
            "   • 'I feel angry' → then 'fix it' for anger tips",
            "   • 'I feel anxious' → then 'fix it' for anxiety relief",
            "   • 'I feel sad' → then 'fix it' for mood boosters",
            "   • 'I feel stressed' → then 'fix it' for stress tips",
            "   • 'I feel happy' → celebration response",
            "",
            "🩹 **PAIN**",
            "   • 'I feel pain' → I'll ask where",
            "   • Tell me: head, chest, stomach, back, knee, ankle, tooth, neck",
            "",
            "🌡️ **WEATHER / SEASONS**",
            "   • 'Hot weather' or 'Summer' → heat tips",
            "   • 'Cold weather' or 'Winter' → cold tips",
            "   • 'Rain' or 'Storm' → weather safety",
            "   • 'Spring' or 'Autumn' → seasonal tips",
            "",
            "🍎 **PHYSICAL NEEDS**",
            "   • 'I feel hungry' → nutrition advice",
            "   • 'I feel tired' → rest recommendations"
        ])
    
    # WEATHER CONDITIONS
    weather_keywords = ['hot', 'cold', 'winter', 'summer', 'autumn', 'fall', 'spring', 
                        'weather', 'temperature', 'humid', 'dry', 'rain', 'storm', 'snow',
                        'heat', 'warm', 'chilly', 'freezing']
    
    if any(word in msg for word in weather_keywords):
        user_mood = {'mood': 'Weather', 'score': -0.2}
        conversation_memory[user_id] = {'last_emotion': None}
        waiting_for_weather_detail[user_id] = True
        return get_weather_response(msg, user_id)
    
    # PHYSICAL PAIN
    elif 'pain' in msg or 'hurt' in msg or 'ache' in msg:
        user_mood = {'mood': 'Pain', 'score': -0.4}
        conversation_memory[user_id] = {'last_emotion': None}
        waiting_for_pain_location[user_id] = True
        return "🩹 **I hear you're in pain.**\n\n📍 **Where exactly do you feel the pain?**\n\nPlease tell me the specific location:\n• head • chest • stomach • back • knee • ankle • tooth • neck\n\nI'll give you specific treatment advice! 💙"
    
    # PHYSICAL NEEDS
    elif 'hungry' in msg or 'starving' in msg:
        user_mood = {'mood': 'Hungry', 'score': -0.2}
        conversation_memory[user_id] = {'last_emotion': None}
        return format_response("HUNGER & MOOD", [
            "🍎 Eat a healthy snack (fruit, nuts, yogurt)",
            "💧 Drink water first (thirst can feel like hunger)",
            "🍽️ Have a balanced meal with protein and carbs",
            "⏰ Don't skip meals - it affects your emotions!"
        ])
    
    elif 'tired' in msg or 'exhausted' in msg or 'sleepy' in msg:
        user_mood = {'mood': 'Tired', 'score': -0.3}
        conversation_memory[user_id] = {'last_emotion': None}
        return format_response("REST & RECHARGE", [
            "😴 Take a 15-20 minute power nap",
            "📱 Step away from screens for 30 minutes",
            "💧 Drink cold water",
            "🧘 Gentle stretches",
            "🛏️ Go to bed 30 minutes earlier tonight"
        ])
    
    # EMOTIONS - Store the emotion for follow-up
    elif 'angry' in msg or 'mad' in msg or 'frustrated' in msg:
        user_mood = {'mood': 'Angry', 'score': -0.6}
        conversation_memory[user_id] = {'last_emotion': 'angry'}
        return format_response("ANGER DETECTED", [
            "I hear that you're feeling angry.",
            "",
            "💡 **Say 'fix it' or 'help me'** and I'll share anger management techniques!",
            "",
            "Remember: Anger is normal, but we can manage it together! 💙"
        ])
    
    elif 'anxious' in msg or 'nervous' in msg or 'worried' in msg:
        user_mood = {'mood': 'Anxious', 'score': -0.5}
        conversation_memory[user_id] = {'last_emotion': 'anxious'}
        return format_response("ANXIETY DETECTED", [
            "I hear that you're feeling anxious.",
            "",
            "💡 **Say 'fix it' or 'help me'** and I'll share calming techniques!",
            "",
            "Anxiety is tough, but these techniques really help! 💙"
        ])
    
    elif 'stress' in msg:
        user_mood = {'mood': 'Stressed', 'score': -0.4}
        conversation_memory[user_id] = {'last_emotion': 'stressed'}
        return format_response("STRESS DETECTED", [
            "I hear that you're feeling stressed.",
            "",
            "💡 **Say 'fix it' or 'help me'** and I'll share stress management tips!",
            "",
            "You've got this! 💙"
        ])
    
    elif 'sad' in msg or 'depressed' in msg or 'lonely' in msg or 'unhappy' in msg:
        user_mood = {'mood': 'Sad', 'score': -0.5}
        conversation_memory[user_id] = {'last_emotion': 'sad'}
        return format_response("SADNESS DETECTED", [
            "I'm sorry you're feeling sad.",
            "",
            "💡 **Say 'fix it' or 'help me'** and I'll share mood-boosting activities!",
            "",
            "Your feelings are valid, and I'm here for you! 💙"
        ])
    
    elif 'happy' in msg or 'joy' in msg or 'excited' in msg or 'great' in msg or 'good' in msg:
        user_mood = {'mood': 'Happy', 'score': 0.7}
        conversation_memory[user_id] = {'last_emotion': 'happy'}
        happy_responses = [
            "🎉 That's wonderful! What's making you happy today? 🎉",
            "🌟 I love your positive energy! Keep spreading that joy! 🌟",
            "💙 Your happiness brightens my day! Tell me more! 💙",
            "✨ You deserve these happy moments! Celebrate them! ✨"
        ]
        return random.choice(happy_responses)
    
    elif 'thank' in msg or 'thanks' in msg:
        user_mood = {'mood': 'Grateful', 'score': 0.3}
        return "You're welcome! 🌟\n\nI'm always here for you. Type **'menu'** anytime to see what I can help with! 💙"
    
    elif msg in ['hi', 'hello', 'hey', 'how are you']:
        user_mood = {'mood': 'Neutral', 'score': 0}
        return format_response("WELCOME TO MINDMATE", [
            "I'm your complete health companion! 💙",
            "",
            "📋 **Type 'menu' to see everything I can help with!**",
            "",
            "Quick examples:",
            "• 'I feel anxious' → then 'fix it'",
            "• 'I feel pain' → then tell me where",
            "• 'Hot weather' → get summer tips",
            "",
            "How are you feeling today?"
        ])
    
    else:
        # If user says "fix it" or "help" without prior emotion
        if is_help_request and not last_emotion:
            return format_response("HOW TO GET HELP", [
                "First, tell me how you're feeling:",
                "",
                "😤 'I feel angry'",
                "😰 'I feel anxious'",
                "😢 'I feel sad'",
                "😫 'I feel stressed'",
                "",
                "Then say **'fix it'** and I'll give you specific techniques! 💙"
            ])
        
        return "💙 **Thanks for sharing.**\n\nType **'menu'** to see what I can help with, or tell me how you're feeling (angry, anxious, sad, happy, etc.)"

def format_response(title, items):
    """Format response with clean headers and bullet points"""
    result = f"**{title}**\n\n"
    for item in items:
        if item:
            result += f"{item}\n"
        else:
            result += "\n"
    return result

def get_weather_response(msg, user_id='default'):
    msg_lower = msg.lower()
    
    if 'hot' in msg_lower or 'heat' in msg_lower or 'summer' in msg_lower:
        return format_response("☀️ HOT WEATHER / SUMMER HEALTH", [
            "**Effects:** Dehydration, heat exhaustion, fatigue, irritability",
            "",
            "**Solutions:**",
            "💧 Drink 8-10 glasses of water daily",
            "🏠 Stay indoors during peak heat (11 AM - 4 PM)",
            "👕 Wear light, loose, light-colored clothing",
            "❄️ Use fans or air conditioning",
            "🍉 Eat water-rich foods (watermelon, cucumber, oranges)",
            "🚿 Take cool showers",
            "",
            "⚠️ **Heat exhaustion signs:** Heavy sweating, weakness, dizziness",
            "🚨 **Heat stroke (emergency!):** Confusion, no sweating, fainting → Call 911!"
        ])
    
    elif 'cold' in msg_lower or 'freezing' in msg_lower or 'winter' in msg_lower:
        return format_response("❄️ COLD WEATHER / WINTER HEALTH", [
            "**Effects:** Dry skin, joint stiffness, colds/flu, seasonal depression",
            "",
            "**Solutions:**",
            "🧥 Layer clothing to trap body heat",
            "🧤 Cover extremities (hat, gloves, warm socks)",
            "💧 Use humidifier indoors for dry air",
            "💊 Take Vitamin D supplements",
            "🏃‍♂️ Keep moving to generate body heat",
            "☕ Drink warm beverages (tea, soup)",
            "",
            "⚠️ **Hypothermia signs:** Shivering, confusion, slurred speech"
        ])
    
    elif 'rain' in msg_lower or 'storm' in msg_lower:
        return format_response("🌧️ RAINY / STORMY WEATHER", [
            "**Effects:** Joint pain, mood changes, fatigue, headaches",
            "",
            "**Solutions:**",
            "🏠 Stay indoors during storms",
            "🔥 Use warm compresses for joint pain",
            "💡 Bright lighting indoors for mood",
            "🎵 Listen to calming music",
            "🧘 Practice indoor exercises/stretches",
            "",
            "☔ **Safety:** Avoid flooded areas, stay away from downed power lines"
        ])
    
    elif 'spring' in msg_lower:
        return format_response("🌸 SPRING HEALTH TIPS", [
            "**Effects:** Seasonal allergies (pollen), more energy, weather changes",
            "",
            "**Solutions:**",
            "💊 Antihistamines for pollen allergies",
            "🚿 Shower after being outside",
            "🪟 Keep windows closed on high pollen days",
            "🌬️ HEPA air purifiers indoors",
            "🧴 Wear sunscreen (UV rays stronger in spring)"
        ])
    
    elif 'autumn' in msg_lower or 'fall' in msg_lower:
        return format_response("🍂 AUTUMN / FALL HEALTH TIPS", [
            "**Effects:** Seasonal allergies, colder weather aches, less sunlight",
            "",
            "**Solutions:**",
            "💊 Allergy meds for ragweed/mold",
            "💊 Take Vitamin D supplements",
            "💉 Get flu shot",
            "🧥 Layer clothing for changing temperatures",
            "🏋️ Indoor exercise as days get shorter"
        ])
    
    else:
        return format_response("🌤️ WEATHER & YOUR HEALTH", [
            "Please tell me more about the weather:",
            "",
            "☀️ 'Hot weather' or 'Summer'",
            "❄️ 'Cold weather' or 'Winter'",
            "🌧️ 'Rain' or 'Storm'",
            "🌸 'Spring' or 'Autumn'",
            "",
            "I'll give you specific health tips! 💙"
        ])

def get_pain_treatment(location, user_id='default'):
    global user_mood
    location_lower = location.lower()
    
    treatments = {
        'head': ("🤕 HEAD PAIN / TENSION", [
            "• Rest in a dark, quiet room",
            "• Apply cold or warm compress",
            "• Stay hydrated",
            "• Gentle neck stretches",
            "• Limit screen time",
            "",
            "⚠️ See a doctor if: Severe, persistent, or with fever"
        ]),
        
        'chest': ("💔 CHEST PAIN - IMPORTANT!", [
            "⚠️ **Seek immediate medical attention (call 911) if:**",
            "• Severe or crushing pain",
            "• Shortness of breath",
            "• Pain spreading to arm/jaw",
            "• Dizziness or nausea",
            "",
            "**For mild/muscular chest pain:**",
            "• Rest",
            "• Apply warm compress",
            "• Deep breathing",
            "",
            "🚨 Your health is the priority!"
        ]),
        
        'stomach': ("🍽️ STOMACH PAIN", [
            "• Rest and avoid heavy meals",
            "• Drink clear fluids",
            "• Apply warm compress",
            "• Try BRAT diet (bananas, rice, applesauce, toast)",
            "• Ginger tea for nausea",
            "",
            "⚠️ See a doctor if: Severe pain, blood, persistent vomiting"
        ]),
        
        'back': ("💪 BACK PAIN", [
            "• Rest on firm surface",
            "• Apply heat or ice",
            "• Gentle stretching",
            "• Maintain good posture",
            "",
            "⚠️ See a doctor if: Pain down legs, numbness, loss of bladder control"
        ]),
        
        'knee': ("🦵 KNEE PAIN", [
            "**RICE Method:**",
            "• **R**est",
            "• **I**ce (15-20 minutes)",
            "• **C**ompression if swollen",
            "• **E**levation",
            "",
            "⚠️ See a doctor if: Can't bear weight, severe swelling"
        ]),
        
        'ankle': ("🦶 ANKLE PAIN", [
            "**RICE Method:**",
            "• **R**est",
            "• **I**ce (15-20 minutes)",
            "• **C**ompression wrap",
            "• **E**levation above heart",
            "",
            "Protect that ankle! 💙"
        ]),
        
        'tooth': ("🦷 TOOTH PAIN", [
            "• Rinse with warm salt water",
            "• Apply cold compress to cheek",
            "• Over-the-counter pain relief",
            "• Avoid hot/cold/sweet foods",
            "",
            "⚠️ **See a dentist ASAP!**"
        ]),
        
        'neck': ("🦒 NECK PAIN", [
            "• Gentle neck stretches",
            "• Apply heat",
            "• Good posture",
            "• Supportive pillow",
            "",
            "Stretch gently! 💙"
        ])
    }
    
    for key in treatments:
        if key in location_lower:
            user_mood = {'mood': f'{key.title()} Pain', 'score': -0.4}
            title, items = treatments[key]
            return format_response(title, items)
    
    user_mood = {'mood': 'Pain', 'score': -0.4}
    return format_response(f"🩹 PAIN IN YOUR {location.upper()}", [
        "**General advice:**",
        "• Rest the area",
        "• Apply ice for 15-20 minutes",
        "• Over-the-counter pain relief if appropriate",
        "",
        "⚠️ See a doctor if severe or persistent",
        "",
        "Take care! 💙"
    ])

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
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            width: 100%;
            max-width: 750px;
            height: 90vh;
            background: white;
            border-radius: 24px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 16px 20px;
            text-align: center;
        }
        .header h1 { font-size: 24px; margin-bottom: 4px; letter-spacing: -0.5px; }
        .header p { font-size: 11px; opacity: 0.85; }
        .mood-bar {
            background: #f8f9fa;
            padding: 10px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #e9ecef;
        }
        .mood-label { font-weight: 600; color: #6c757d; font-size: 13px; }
        .mood-value {
            font-weight: 700;
            color: #667eea;
            padding: 4px 14px;
            background: #e8eaff;
            border-radius: 20px;
            font-size: 13px;
        }
        .messages {
            flex: 1;
            overflow-y: auto;
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .message {
            display: flex;
            gap: 8px;
            animation: fadeIn 0.3s ease;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .user { justify-content: flex-end; }
        .user .bubble {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 20px 20px 5px 20px;
        }
        .assistant .bubble {
            background: #f0f2f5;
            color: #1a1a2e;
            border-radius: 20px 20px 20px 5px;
        }
        .bubble {
            max-width: 80%;
            padding: 10px 16px;
            white-space: pre-line;
            font-size: 14px;
            line-height: 1.45;
        }
        .bubble strong { color: inherit; }
        .input-area {
            padding: 16px;
            border-top: 1px solid #e9ecef;
            display: flex;
            gap: 10px;
            background: white;
        }
        input {
            flex: 1;
            padding: 12px;
            border: 2px solid #e9ecef;
            border-radius: 12px;
            font-size: 14px;
            font-family: inherit;
            transition: border-color 0.2s;
        }
        input:focus { outline: none; border-color: #667eea; }
        button {
            padding: 12px 24px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 12px;
            cursor: pointer;
            font-weight: 600;
            font-size: 14px;
            transition: transform 0.2s;
        }
        button:hover { transform: translateY(-1px); }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: #f1f1f1; border-radius: 3px; }
        ::-webkit-scrollbar-thumb { background: #667eea; border-radius: 3px; }
        @media (max-width: 600px) {
            .bubble { max-width: 85%; font-size: 13px; }
            .header h1 { font-size: 20px; }
            button { padding: 10px 18px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧠 MindMate</h1>
            <p>Complete Health Companion | Emotions · Pain · Weather · Physical Needs</p>
        </div>
        <div class="mood-bar">
            <span class="mood-label">Current Status:</span>
            <span class="mood-value" id="moodValue">Neutral</span>
        </div>
        <div class="messages" id="messages">
            <div class="message assistant">
                <div class="bubble"><strong>Welcome to MindMate! 💙</strong><br><br>Type <strong>'menu'</strong> to see everything I can help with!<br><br>Quick examples:<br>• "I feel anxious" → then "fix it"<br>• "I feel pain" → then tell me where<br>• "Hot weather" → get summer tips<br><br>How are you feeling today?</div>
            </div>
        </div>
        <div class="input-area">
            <input type="text" id="input" placeholder="Type your message..." onkeypress="if(event.key==='Enter') send()" autofocus>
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
                    let moodText = data.mood.mood || 'Neutral';
                    moodValue.textContent = moodText;
                }
            } catch(error) {
                addMessage('❌ Error connecting to server. Make sure it\'s running.', 'assistant');
            }
        }
        
        function addMessage(text, sender) {
            const div = document.createElement('div');
            div.className = `message ${sender}`;
            div.innerHTML = `<div class="bubble">${text.replace(/\\n/g, '<br>').replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')}</div>`;
            messagesDiv.appendChild(div);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
        
        input.focus();
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    print('=' * 55)
    print('🧠 MindMate - Complete Health Companion')
    print('📍 http://localhost:5000')
    print('=' * 55)
    print('📋 Try these commands:')
    print('   • Type "menu" - See all features')
    print('   • Type "I feel anxious" then "fix it"')
    print('   • Type "I feel pain" then tell me where')
    print('   • Type "hot weather" for summer tips')
    print('=' * 55)
    server = HTTPServer(('localhost', 5000), MindMateHandler)
    server.serve_forever()
