import json
from http.server import HTTPServer, BaseHTTPRequestHandler

# Simple conversation memory
last_emotion = None

def get_response(message):
    global last_emotion
    msg = message.lower()
    
    # MENU
    if msg == 'menu':
        return """📋 **MINDMATE MENU**
        
😊 **EMOTIONS**
• "I feel angry" → then "fix it"
• "I feel anxious" → then "fix it"  
• "I feel sad" → then "fix it"

🩹 **PAIN**
• "I feel pain" → then tell me where (head, chest, knee, etc.)

🌡️ **WEATHER**
• "hot weather" or "cold weather"
• "rain" or "summer" or "winter"

🍎 **PHYSICAL**
• "I feel hungry" or "I feel tired"

Type your concern and I'll help! 💙"""
    
    # HELP REQUESTS (fix it)
    if msg in ['fix it', 'fix', 'help', 'help me', 'yes']:
        if last_emotion == 'angry':
            return """🔧 **ANGER MANAGEMENT**
• Take 5 deep breaths
• Step away for 10 minutes
• Write down what's bothering you
• Go for a quick walk
• Count backward from 100

Try one now! 💪"""
        
        elif last_emotion == 'anxious':
            return """🌿 **ANXIETY RELIEF**
• 4-7-8 breathing: Inhale 4 sec, hold 7, exhale 8
• Name 5 things you can see
• Listen to calm music
• Drink cold water slowly

Try breathing now! 🌊"""
        
        elif last_emotion == 'sad':
            return """💙 **FEEL BETTER**
• Call a friend
• Watch something funny
• Go outside for 5 minutes
• Listen to upbeat music
• Write 3 things you're grateful for

You're not alone! 💙"""
        
        elif last_emotion == 'stressed':
            return """📝 **STRESS RELIEF**
• Make a to-do list
• Take 5 minutes to breathe
• Talk to someone you trust
• Take a short walk

You've got this! 💙"""
        
        else:
            return "First tell me how you feel (angry, anxious, sad), then say 'fix it' for tips! 💙"
    
    # EMOTIONS
    if 'angry' in msg or 'mad' in msg:
        last_emotion = 'angry'
        return """😤 **I hear your anger.**

Say **'fix it'** and I'll give you anger management techniques!

Remember: Anger is normal. Let's work through it together. 💙"""
    
    if 'anxious' in msg or 'nervous' in msg or 'worried' in msg:
        last_emotion = 'anxious'
        return """😰 **I hear your anxiety.**

Say **'fix it'** and I'll share calming techniques!

Anxiety is tough, but these really help! 💙"""
    
    if 'sad' in msg or 'depressed' in msg or 'lonely' in msg:
        last_emotion = 'sad'
        return """😢 **I hear your sadness.**

Say **'fix it'** and I'll share mood-boosting activities!

Your feelings are valid. I'm here for you! 💙"""
    
    if 'stress' in msg:
        last_emotion = 'stressed'
        return """😫 **I hear your stress.**

Say **'fix it'** and I'll share stress management tips! 💙"""
    
    if 'happy' in msg or 'great' in msg or 'good' in msg:
        last_emotion = 'happy'
        return "🎉 That's wonderful! I'm glad you're feeling happy! Tell me more! 🎉"
    
    # PAIN
    if 'pain' in msg:
        last_emotion = None
        return """🩹 **Where is your pain?**

Tell me the location:
• head • chest • stomach • back • knee • ankle • tooth • neck

I'll give you specific advice! 💙"""
    
    if 'head' in msg and last_emotion != 'pain':
        return """🤕 **HEAD PAIN TIPS**
• Rest in dark, quiet room
• Apply cold compress
• Drink water
• Limit screen time

⚠️ See doctor if severe! 💙"""
    
    if 'chest' in msg:
        return """💔 **CHEST PAIN - IMPORTANT!**

⚠️ Call 911 immediately if:
• Severe pain
• Shortness of breath
• Pain spreading to arm/jaw

For mild pain: rest and apply warm compress.

Your health is priority! 🚨"""
    
    if 'knee' in msg:
        return """🦵 **KNEE PAIN RELIEF**
• Rest the knee
• Apply ice 15-20 minutes
• Elevate your leg
• Use compression wrap if swollen

⚠️ See doctor if can't bear weight! 💙"""
    
    if 'stomach' in msg:
        return """🍽️ **STOMACH PAIN RELIEF**
• Rest and drink clear fluids
• Apply warm compress
• Eat light foods (bananas, rice, toast)
• Ginger tea for nausea

⚠️ See doctor if severe pain! 💙"""
    
    if 'back' in msg:
        return """💪 **BACK PAIN RELIEF**
• Rest on firm surface
• Apply heat or ice
• Gentle stretching
• Maintain good posture

⚠️ See doctor if pain down legs! 💙"""
    
    if 'ankle' in msg:
        return """🦶 **ANKLE PAIN RELIEF**
• Rest the ankle
• Apply ice 15-20 minutes
• Wrap with bandage
• Keep ankle elevated

Rest that ankle! 💙"""
    
    if 'tooth' in msg:
        return """🦷 **TOOTH PAIN RELIEF**
• Rinse with warm salt water
• Apply cold compress to cheek
• Take pain reliever if needed

⚠️ See a dentist ASAP! 🦷"""
    
    # WEATHER
    if 'hot' in msg or 'summer' in msg:
        return """☀️ **HOT WEATHER TIPS**
• Drink lots of water
• Stay indoors 11am-4pm
• Wear light clothing
• Use fans/AC
• Take cool showers

⚠️ Watch for heat exhaustion! 🧊"""
    
    if 'cold' in msg or 'winter' in msg:
        return """❄️ **COLD WEATHER TIPS**
• Layer your clothing
• Cover head, hands, feet
• Use humidifier indoors
• Drink warm beverages
• Take Vitamin D

Stay warm! 🔥"""
    
    if 'rain' in msg:
        return """🌧️ **RAINY WEATHER TIPS**
• Stay indoors
• Use warm compresses for joint pain
• Bright lights for mood
• Indoor exercises

Stay dry! ☂️"""
    
    # PHYSICAL NEEDS
    if 'hungry' in msg:
        return """🍎 **HUNGRY?**
• Eat a healthy snack
• Drink water first
• Have a balanced meal
• Don't skip meals!

Food affects your mood! 🍕"""
    
    if 'tired' in msg:
        return """😴 **NEED REST?**
• Take a 15-20 min nap
• Step away from screens
• Drink cold water
• Gentle stretches
• Go to bed earlier

You deserve rest! 💤"""
    
    # GREETINGS
    if msg in ['hi', 'hello', 'hey']:
        return """👋 Hello! I'm MindMate.

Type **'menu'** to see everything I can help with!

Quick examples:
• "I feel anxious" then "fix it"
• "I feel pain" then tell me where
• "hot weather" for summer tips

How are you feeling today? 💙"""
    
    # DEFAULT
    return """💙 I'm here to help!

Type **'menu'** to see all features, or tell me:
• "I feel anxious/angry/sad"
• "I feel pain"
• "hot weather" or "cold weather"
• "I feel hungry" or "I feel tired"

What would you like help with? 🫂"""

class MindMateHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML.encode())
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
            self.wfile.write(json.dumps({'response': response}).encode())
        else:
            self.send_response(404)
            self.end_headers()

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>MindMate</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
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
            height: 85vh;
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
        .header h1 { font-size: 26px; }
        .header p { font-size: 12px; opacity: 0.9; }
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
        }
        .user { justify-content: flex-end; }
        .user .bubble {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 18px 18px 5px 18px;
        }
        .assistant .bubble {
            background: #f0f2f5;
            color: #1a1a2e;
            border-radius: 18px 18px 18px 5px;
        }
        .bubble {
            max-width: 80%;
            padding: 10px 15px;
            white-space: pre-line;
            font-size: 14px;
            line-height: 1.5;
        }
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
        }
        input:focus { outline: none; border-color: #667eea; }
        button {
            padding: 12px 24px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 12px;
            cursor: pointer;
            font-weight: bold;
        }
        button:hover { transform: scale(1.02); }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧠 MindMate</h1>
            <p>Emotions · Pain · Weather · Physical Needs</p>
        </div>
        <div class="messages" id="messages">
            <div class="message assistant">
                <div class="bubble">Hello! I'm MindMate 💙<br><br>Type <b>'menu'</b> to see everything I can help with!<br><br>Try: "I feel anxious" then "fix it"</div>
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
            } catch(error) {
                addMessage('Error connecting to server.', 'assistant');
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
    print('=' * 50)
    print('🧠 MindMate Running!')
    print('📍 http://localhost:5000')
    print('=' * 50)
    print('Try: menu, I feel anxious, fix it')
    print('=' * 50)
    server = HTTPServer(('localhost', 5000), MindMateHandler)
    server.serve_forever()
