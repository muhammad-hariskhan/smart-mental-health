import json
from http.server import HTTPServer, BaseHTTPRequestHandler

last_emotion = None

def box_response(title, lines, icon="💙"):
    width = 55
    border = "╔" + "═" * (width - 2) + "╗"
    bottom = "╚" + "═" * (width - 2) + "╝"
    
    result = border + "\n"
    result += f"║{icon} {title:<{width-4}}{icon}║\n"
    result += "╠" + "═" * (width - 2) + "╣\n"
    
    for line in lines:
        if line == "":
            result += f"║{' ' * (width - 2)}║\n"
        else:
            result += f"║  {line:<{width-4}}║\n"
    
    result += bottom
    return result

def get_response(message):
    global last_emotion
    msg = message.lower().strip()
    
    if msg in ['menu', 'help']:
        return box_response("MINDMATE MENU", [
            "",
            "😊 EMOTIONS:",
            "   • 'I feel angry' → then 'fix it'",
            "   • 'I feel anxious' → then 'fix it'",
            "   • 'I feel sad' → then 'fix it'",
            "",
            "🩹 PAIN:",
            "   • 'I feel pain' → then tell me where",
            "   • head, chest, stomach, back, knee, ankle, tooth, neck",
            "",
            "🌡️ WEATHER:",
            "   • 'hot weather' or 'summer'",
            "   • 'cold weather' or 'winter'",
            "   • 'rain' or 'spring'",
            "",
            "🍎 PHYSICAL:",
            "   • 'I feel hungry'",
            "   • 'I feel tired'",
            "",
            "Type your concern and I'll help! 💙"
        ], icon="📋")
    
    if msg in ['fix it', 'fix', 'help', 'yes']:
        if last_emotion == 'angry':
            return box_response("ANGER MANAGEMENT", [
                "",
                "✓ Take 5 deep breaths",
                "✓ Step away for 10 minutes",
                "✓ Write down what's bothering you",
                "✓ Go for a quick walk",
                "✓ Count backward from 100",
                "✓ Listen to calming music"
            ], icon="🔧")
        
        elif last_emotion == 'anxious':
            return box_response("ANXIETY RELIEF", [
                "",
                "✓ 4-7-8 Breathing:",
                "  Inhale 4 sec, hold 7 sec, exhale 8 sec",
                "",
                "✓ Grounding Exercise:",
                "  5 things you see",
                "  4 things you feel",
                "  3 things you hear",
                "  2 things you smell",
                "  1 thing you taste",
                "",
                "✓ Listen to calming music"
            ], icon="🌿")
        
        elif last_emotion == 'sad':
            return box_response("MOOD BOOSTERS", [
                "",
                "✓ Call a friend or family member",
                "✓ Watch a funny video",
                "✓ Go outside for fresh air",
                "✓ Listen to upbeat music",
                "✓ Write 3 things you're grateful for"
            ], icon="💙")
        
        else:
            return box_response("HOW TO GET HELP", [
                "",
                "First tell me how you're feeling:",
                "",
                "• 'I feel angry'",
                "• 'I feel anxious'",
                "• 'I feel sad'",
                "",
                "Then say 'fix it' for tips!"
            ], icon="💡")
    
    if 'angry' in msg:
        last_emotion = 'angry'
        return box_response("ANGER DETECTED", [
            "",
            "I hear that you're feeling angry.",
            "",
            "💡 Say 'fix it' for anger management tips!",
            "",
            "Let's work through this together."
        ], icon="😤")
    
    if 'anxious' in msg:
        last_emotion = 'anxious'
        return box_response("ANXIETY DETECTED", [
            "",
            "I hear that you're feeling anxious.",
            "",
            "💡 Say 'fix it' for calming techniques!",
            "",
            "You're safe right now."
        ], icon="😰")
    
    if 'sad' in msg:
        last_emotion = 'sad'
        return box_response("SADNESS DETECTED", [
            "",
            "I'm sorry you're feeling sad.",
            "",
            "💡 Say 'fix it' for mood-boosting tips!",
            "",
            "You're not alone."
        ], icon="😢")
    
    if 'pain' in msg:
        return box_response("PAIN LOCATION", [
            "",
            "Where is your pain? Tell me:",
            "",
            "• head • chest • stomach",
            "• back • knee • ankle",
            "• tooth • neck"
        ], icon="🩹")
    
    if 'chest' in msg:
        return box_response("CHEST PAIN - IMPORTANT!", [
            "",
            "🚨 CALL 911 IMMEDIATELY IF:",
            "• Severe or crushing pain",
            "• Shortness of breath",
            "• Pain spreading to arm/jaw",
            "",
            "For mild pain: Rest and apply warm compress"
        ], icon="💔")
    
    if 'head' in msg:
        return box_response("HEAD PAIN RELIEF", [
            "",
            "✓ Rest in dark, quiet room",
            "✓ Apply cold compress",
            "✓ Drink water",
            "✓ Limit screen time"
        ], icon="🤕")
    
    if 'knee' in msg:
        return box_response("KNEE PAIN RELIEF", [
            "",
            "✓ Rest the knee",
            "✓ Apply ice for 15-20 min",
            "✓ Elevate the leg",
            "✓ Use compression wrap if swollen"
        ], icon="🦵")
    
    if 'hot' in msg or 'summer' in msg:
        return box_response("HOT WEATHER TIPS", [
            "",
            "✓ Drink 8-10 glasses of water daily",
            "✓ Stay indoors 11 AM - 4 PM",
            "✓ Wear light clothing",
            "✓ Use fans or AC",
            "✓ Take cool showers"
        ], icon="☀️")
    
    if 'cold' in msg or 'winter' in msg:
        return box_response("COLD WEATHER TIPS", [
            "",
            "✓ Layer your clothing",
            "✓ Cover head, hands, feet",
            "✓ Drink warm beverages",
            "✓ Take Vitamin D"
        ], icon="❄️")
    
    if 'hungry' in msg:
        return box_response("HUNGER & MOOD", [
            "",
            "✓ Eat a healthy snack",
            "✓ Drink water first",
            "✓ Have a balanced meal",
            "✓ Don't skip meals!"
        ], icon="🍎")
    
    if 'tired' in msg:
        return box_response("REST & RECHARGE", [
            "",
            "✓ Take a 15-20 min power nap",
            "✓ Step away from screens",
            "✓ Drink cold water",
            "✓ Do gentle stretches"
        ], icon="😴")
    
    return box_response("MINDMATE", [
        "",
        "Type 'menu' to see all features!",
        "",
        "You can tell me about:",
        "• Emotions (angry, anxious, sad)",
        "• Pain (tell me where)",
        "• Weather (hot, cold)",
        "• Physical (hungry, tired)",
        "",
        "How can I help you today?"
    ], icon="🧠")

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
            length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(length).decode())
            response = get_response(data.get('message', ''))
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'response': response}).encode())

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>MindMate</title>
    <meta charset="UTF-8">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Courier New', monospace;
            background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            width: 100%;
            max-width: 750px;the
            height: 90vh;
            background: #0a0a0f;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.5);
            display: flex;
            flex-direction: column;
            overflow: hidden;
            border: 1px solid #2a2a3e;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #00ff9d;
            padding: 16px 20px;
            text-align: center;
        }
        .header h1 { font-size: 24px; }
        .header p { font-size: 11px; opacity: 0.7; }
        .messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }
        .message { display: flex; gap: 10px; }
        .user { justify-content: flex-end; }
        .user .bubble {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 16px 16px 4px 16px;
            white-space: pre-wrap;
        }
        .assistant .bubble {
            background: #0a0a0f;
            color: #00ff9d;
            border-radius: 16px 16px 16px 4px;
            border: 1px solid #2a2a4e;
            white-space: pre-wrap;
        }
        .bubble {
            max-width: 85%;
            padding: 12px 16px;
            font-size: 13px;
            line-height: 1.5;
            font-family: monospace;
        }
        .input-area {
            padding: 16px;
            border-top: 1px solid #2a2a3e;
            display: flex;
            gap: 10px;
            background: #0a0a0f;
        }
        input {
            flex: 1;
            padding: 12px;
            background: #1a1a2e;
            border: 1px solid #2a2a4e;
            border-radius: 12px;
            font-size: 14px;
            font-family: monospace;
            color: #00ff9d;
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
        button:hover { opacity: 0.9; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧠 MINDMATE</h1>
            <p>Emotions · Pain · Weather · Physical Needs</p>
        </div>
        <div class="messages" id="messages">
            <div class="message assistant">
                <div class="bubble">╔════════════════════════════════════════╗<br>║💙         WELCOME TO MINDMATE         💙║<br>╠════════════════════════════════════════╣<br>║  Type 'menu' to see all commands!      ║<br>║                                        ║<br>║  Try: 'I feel anxious' then 'fix it'   ║<br>║  Try: 'I feel pain' then 'chest'       ║<br>║                                        ║<br>║  How are you feeling today?            ║<br>╚════════════════════════════════════════╝</div>
            </div>
        </div>
        <div class="input-area">
            <input type="text" id="input" placeholder="➤ type your message..." onkeypress="if(event.key==='Enter') send()" autofocus>
            <button onclick="send()">SEND</button>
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
                addMessage('❌ Error connecting', 'assistant');
            }
            input.focus();
        }
        function addMessage(text, sender) {
            const div = document.createElement('div');
            div.className = `message ${sender}`;
            div.innerHTML = `<div class="bubble">${text}</div>`;
            messagesDiv.appendChild(div);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    print('═' * 50)
    print('🧠 MINDMATE - RUNNING')
    print('📍 http://localhost:5000')
    print('═' * 50)
    server = HTTPServer(('localhost', 5000), MindMateHandler)
    server.serve_forever()
