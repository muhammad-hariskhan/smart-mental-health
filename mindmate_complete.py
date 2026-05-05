import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import random
from urllib.parse import parse_qs, urlparse

# Conversation memory and mood tracking
conversation_memory = {}
user_mood = {'mood': 'neutral', 'score': 0}
waiting_for_pain_location = {}
waiting_for_weather_detail = {}

def get_response(message, user_id='default'):
    global user_mood, waiting_for_pain_location, waiting_for_weather_detail
    
    msg = message.lower()
    last_topic = conversation_memory.get(user_id, {}).get('last_topic', None)
    is_follow_up = any(word in msg for word in ['fix', 'help', 'stop', 'handle', 'deal', 'do about', 'can i']) and last_topic
    
    # Check if we're waiting for pain location
    if waiting_for_pain_location.get(user_id, False):
        waiting_for_pain_location[user_id] = False
        return get_pain_treatment(message, user_id)
    
    # Check if we're waiting for weather details
    if waiting_for_weather_detail.get(user_id, False):
        waiting_for_weather_detail[user_id] = False
        return get_weather_advice(message, user_id)
    
    # WEATHER AND SEASON CONDITIONS
    weather_keywords = ['hot', 'cold', 'winter', 'summer', 'autumn', 'fall', 'spring', 
                        'weather', 'temperature', 'humid', 'dry', 'rain', 'storm', 'snow',
                        'heat', 'cool', 'warm', 'chilly', 'freezing']
    
    if any(word in msg for word in weather_keywords):
        user_mood = {'mood': 'weather concern', 'score': -0.2}
        conversation_memory[user_id] = {'last_topic': 'weather'}
        waiting_for_weather_detail[user_id] = True
        return get_weather_response(msg, user_id)
    
    # PHYSICAL PAIN
    elif 'pain' in msg or 'hurt' in msg or 'ache' in msg:
        user_mood = {'mood': 'physical pain', 'score': -0.4}
        conversation_memory[user_id] = {'last_topic': 'pain'}
        waiting_for_pain_location[user_id] = True
        return "🩹 **I hear you're in pain.** 🩹\n\nWhere exactly do you feel the pain?\n\nPlease tell me the specific location (examples: head, chest, stomach, back, knee, ankle, arm, neck, tooth, etc.)\n\nI'll give you specific advice for that area! 💙"
    
    # Physical needs
    elif 'hungry' in msg or 'starving' in msg:
        user_mood = {'mood': 'hungry', 'score': -0.2}
        conversation_memory[user_id] = {'last_topic': 'hungry'}
        return "🍎 **Hunger affects mood!** 🍎\n\nTry:\n• Eat a healthy snack (fruit, nuts, yogurt)\n• Drink water first (thirst can feel like hunger)\n• Have a balanced meal with protein and carbs\n• Don't skip meals - it affects your emotions!\n\nFood fuels feelings! What will you eat? 🍕"
    
    elif 'tired' in msg or 'exhausted' in msg:
        user_mood = {'mood': 'tired', 'score': -0.3}
        conversation_memory[user_id] = {'last_topic': 'tired'}
        return "😴 **Rest needed!** 😴\n\nTry:\n• 15-20 min power nap\n• Step away from screens for 30 min\n• Drink cold water\n• Gentle stretches\n• Go to bed 30 min earlier tonight\n\nYou deserve rest! 💤"
    
    # Emotions
    elif 'angry' in msg or 'mad' in msg or 'frustrated' in msg:
        user_mood = {'mood': 'angry', 'score': -0.6}
        conversation_memory[user_id] = {'last_topic': 'angry'}
        if is_follow_up or any(word in msg for word in ['fix', 'yes']):
            return "🔧 **Anger Management:**\n\n• Take 5 deep breaths (inhale 4 sec, hold 4, exhale 4)\n• Step away from the situation for 10 minutes\n• Write down what's bothering you then tear it up!\n• Go for a quick walk\n• Count backward from 100 slowly\n• Squeeze a stress ball or pillow\n\nTry one now! You've got this! 💪"
        else:
            return "I hear your anger. 🔧\n\nWould you like anger management techniques? Just say 'fix it' or 'help me'\n\nRemember: Anger is normal, but we can manage it together! 💙"
    
    elif 'anxious' in msg or 'nervous' in msg or 'worried' in msg or 'stress' in msg:
        user_mood = {'mood': 'anxious', 'score': -0.5}
        conversation_memory[user_id] = {'last_topic': 'anxious'}
        if is_follow_up or any(word in msg for word in ['fix', 'yes', 'calm']):
            return "🌿 **Anxiety Relief:**\n\n• 4-7-8 breathing: Inhale 4 sec, hold 7 sec, exhale 8 sec (repeat 5x)\n• Grounding: Name 5 things you see, 4 you feel, 3 you hear\n• Listen to calming music for 2 minutes\n• Drink cold water slowly\n• Progressive muscle relaxation\n\nTry the breathing exercise now! 🌊"
        else:
            return "I hear your anxiety. 🌿\n\nWould you like calming techniques? Say 'fix it' or 'help me calm down'\n\nAnxiety is tough, but these techniques really help! 💙"
    
    elif 'sad' in msg or 'depressed' in msg or 'lonely' in msg:
        user_mood = {'mood': 'sad', 'score': -0.5}
        conversation_memory[user_id] = {'last_topic': 'sad'}
        if is_follow_up or any(word in msg for word in ['fix', 'yes', 'better']):
            return "💙 **Lift Your Mood:**\n\n• Call or text a friend/family member\n• Watch your favorite comedy or funny video\n• Go outside for fresh air (5-10 minutes)\n• Listen to upbeat music\n• Write down 3 things you're grateful for\n• Do one small thing you enjoy\n\nRemember: This feeling will pass. You're not alone! 💙"
        else:
            return "I'm sorry you're feeling sad. 💙\n\nWould you like suggestions to feel better? Say 'fix it' or 'help me feel better'\n\nYour feelings are valid, and I'm here for you! 💙"
    
    elif 'happy' in msg or 'joy' in msg or 'excited' in msg:
        user_mood = {'mood': 'happy', 'score': 0.7}
        happy_responses = [
            "🎉 That's wonderful! What's making you happy today? 🎉",
            "🌟 I love your positive energy! Keep spreading that joy! 🌟",
            "💙 Your happiness brightens my day! Tell me more! 💙",
            "✨ You deserve these happy moments! Celebrate them! ✨"
        ]
        return random.choice(happy_responses)
    
    elif 'thank' in msg or 'thanks' in msg:
        user_mood = {'mood': 'grateful', 'score': 0.3}
        return "You're welcome! 🌟\n\nI'm always here for you. How are you feeling now? 💙"
    
    elif msg in ['hi', 'hello', 'hey', 'how are you']:
        user_mood = {'mood': 'neutral', 'score': 0}
        return "Hello! 👋\n\nI'm MindMate, your complete health companion. I can help with:\n\n🌡️ **Weather/Seasons** - Tell me about hot, cold, winter, summer, etc.\n🩹 **Pain** - Tell me \"I feel pain\" and I'll ask where\n😊 **Emotions** - angry, anxious, sad, happy\n🍎 **Physical needs** - hungry, tired\n\nHow can I help you today? 💙"
    
    else:
        return "Thanks for sharing. 💙\n\nHow are you feeling? You can tell me about:\n• Weather (hot, cold, winter, summer)\n• Pain (head, chest, stomach, etc.)\n• Emotions (angry, anxious, sad, happy)\n• Physical needs (hungry, tired)\n\nI'm here to listen and help! 🫂"

def get_weather_response(msg, user_id='default'):
    msg_lower = msg.lower()
    
    if 'hot' in msg_lower or 'heat' in msg_lower or 'summer' in msg_lower:
        return "☀️ **Hot Weather / Summer Health Tips** ☀️\n\n**Effects:** Dehydration, heat exhaustion, fatigue, irritability, sleep issues\n\n**Solutions:**\n• Drink 8-10 glasses of water daily (more if sweating)\n• Stay indoors during peak heat (11 AM - 4 PM)\n• Wear light, loose, light-colored clothing\n• Use fans or air conditioning\n• Eat water-rich foods (watermelon, cucumber, oranges)\n• Take cool showers\n• Never leave anyone in parked cars\n\n⚠️ **Heat exhaustion signs:** Heavy sweating, weakness, dizziness, nausea\n🚨 **Heat stroke signs (emergency!):** Confusion, no sweating, fainting - call 911!\n\nStay cool and hydrated! 🧊"
    
    elif 'cold' in msg_lower or 'freezing' in msg_lower or 'winter' in msg_lower:
        return "❄️ **Cold Weather / Winter Health Tips** ❄️\n\n**Effects:** Dry skin, joint stiffness, colds/flu, seasonal depression, low vitamin D\n\n**Solutions:**\n• Layer clothing to trap body heat\n• Cover extremities (hat, gloves, warm socks)\n• Stay dry - wet clothing increases heat loss\n• Use humidifier indoors for dry air\n• Take Vitamin D supplements (less sun)\n• Keep moving to generate body heat\n• Drink warm beverages (tea, soup)\n• Moisturize skin to prevent cracking\n\n⚠️ **Hypothermia signs (emergency!):** Shivering, confusion, slurred speech\n🧣 **Frostbite signs:** Numbness, white/gray skin color\n\nStay warm and cozy! 🔥"
    
    elif 'rain' in msg_lower or 'storm' in msg_lower or 'wet' in msg_lower:
        return "🌧️ **Rainy / Stormy Weather Tips** 🌧️\n\n**Effects:** Joint pain (barometric pressure changes), mood changes, fatigue, headaches\n\n**Solutions:**\n• Stay indoors during storms\n• Use warm compresses for joint pain\n• Bright lighting indoors for mood\n• Listen to calming music\n• Practice indoor exercises/stretches\n• Keep emergency kit ready\n• Avoid flooded areas\n\n☔ **Safety tips:**\n• Don't drive through flood waters\n• Stay away from downed power lines\n• Have flashlights and batteries ready\n\nStay safe and dry! ☂️"
    
    elif 'humid' in msg_lower or 'humidity' in msg_lower:
        return "💧 **High Humidity Tips** 💧\n\n**Effects:** Difficulty breathing, fatigue, dehydration (even if not thirsty!), skin irritation\n\n**Solutions:**\n• Drink extra water\n• Use dehumidifier indoors\n• Wear breathable fabrics (cotton, linen)\n• Avoid strenuous outdoor activities\n• Take cool showers\n• Use anti-chafing products\n• Air conditioning helps remove humidity\n\n⚠️ High humidity + heat = higher heat exhaustion risk!\n\nStay dry and comfortable! 💙"
    
    elif 'dry' in msg_lower or 'arid' in msg_lower:
        return "🏜️ **Dry Weather / Low Humidity Tips** 🏜️\n\n**Effects:** Dry skin, chapped lips, bloody nose, sore throat, static electricity, eye irritation\n\n**Solutions:**\n• Use humidifier indoors (aim for 30-50% humidity)\n• Drink extra water (dry air dehydrates faster)\n• Apply moisturizer immediately after bathing\n• Use saline nasal spray\n• Lip balm for chapped lips\n• Eye drops for dry eyes\n• Houseplants increase humidity naturally\n• Keep water bottle at desk\n\nKeep your skin and airways hydrated! 💧"
    
    elif 'autumn' in msg_lower or 'fall' in msg_lower:
        return "🍂 **Autumn / Fall Health Tips** 🍂\n\n**Effects:** Seasonal allergies (ragweed, mold), colder weather aches, less sunlight = lower mood, back-to-school germs\n\n**Solutions:**\n• Allergy meds for ragweed/mold\n• Vitamin D supplements (less sun exposure)\n• Get flu shot (fall is flu season start)\n• Layer clothing for changing temperatures\n• Rake leaves carefully (bend knees, not back!)\n• Indoor exercise as days get shorter\n• Light therapy lamp for mood\n• Eat seasonal veggies (pumpkin, squash, apples)\n\nEnjoy the colorful season while staying healthy! 🍁"
    
    elif 'spring' in msg_lower:
        return "🌸 **Spring Health Tips** 🌸\n\n**Effects:** Seasonal allergies (pollen), more energy (more sunlight), spring cleaning injuries, weather changes\n\n**Solutions:**\n• Antihistamines for pollen allergies\n• Shower after being outside (wash pollen off)\n• Keep windows closed on high pollen days\n• HEPA air purifiers indoors\n• Gradual increase in outdoor activity\n• Stretch before gardening/cleaning\n• Wear sunscreen (UV rays stronger in spring)\n• Manage daylight saving time sleep changes\n\n🌼 **Allergy alert:** Tree pollen peaks in spring!\n\nWelcome the new season! 🌷"
    
    elif 'snow' in msg_lower:
        return "⛄ **Snow Weather Tips** ⛄\n\n**Effects:** Cold stress, falls/injuries, driving hazards, cabin fever\n\n**Solutions:**\n• Shovel snow carefully (push, don't lift heavy)\n• Warm up indoors every 20-30 minutes outside\n• Wear waterproof boots with good traction\n• Keep emergency kit in car (blankets, snacks, water)\n• Salt/sand walkways to prevent ice falls\n• Use proper lifting technique for heavy snow\n• Take Vitamin D (less sun exposure)\n• Stay connected with loved ones\n\n🚨 **Warning signs to go inside:** Shivering, numbness, confusion\n\nStay safe in the snow! ❄️"
    
    elif 'storm' in msg_lower or 'thunder' in msg_lower:
        return "⛈️ **Thunderstorm Safety Tips** ⛈️\n\n**Effects:** Anxiety (especially with loud thunder), power outages, flooding risk, pets get scared\n\n**Solutions:**\n• Stay indoors during storm\n• Unplug electronics before storm hits\n• Have flashlights and batteries ready\n• Stay away from windows and plumbing\n• Don't use corded electronics\n• Wait 30 minutes after last thunder to go out\n• Comfort anxious pets with blankets/distractions\n• Deep breathing for storm anxiety\n\n⚡ **Lightning safety:** When thunder roars, go indoors!\n\nStay safe and calm during storms! 🌩️"
    
    else:
        return "🌤️ **Weather & Your Health** 🌤️\n\nCould you tell me more about the weather condition?\n\nExamples:\n• **Hot** - Summer, heat wave\n• **Cold** - Winter, freezing\n• **Rain** - Storms, humidity\n• **Season** - Spring, Autumn\n\nI'll give you specific health tips for that weather! 💙"

def get_pain_treatment(location, user_id='default'):
    global user_mood
    location_lower = location.lower()
    
    pain_treatments = {
        'head': ("🤕 **Head Pain/Tension** 🤕\n\n• Rest in a dark, quiet room\n• Apply cold or warm compress\n• Stay hydrated (drink water!)\n• Gentle neck stretches\n• Over-the-counter pain relief if appropriate\n• Limit screen time\n• Caffeine can help or worsen - know your triggers\n\n⚠️ See a doctor if: Severe, persistent, or with fever/nausea\n\nTry resting now! 💙"),
        
        'chest': ("💔 **Chest Pain - IMPORTANT!** 💔\n\n⚠️ **Seek immediate medical attention (call 911) if:**\n• Severe or crushing pain\n• Shortness of breath\n• Pain spreading to arm/jaw/back\n• Dizziness, nausea, cold sweat\n• Feeling of doom\n\n**For mild/muscular chest pain:**\n• Rest and avoid strenuous activity\n• Apply warm compress\n• Gentle stretching\n• Deep breathing\n• Anxiety can cause chest tightness - try grounding\n\n**Your health is the priority! Don't wait if concerned!** 🚨"),
        
        'stomach': ("🍽️ **Stomach/Abdominal Pain** 🍽️\n\n• Rest and avoid heavy meals\n• Drink clear fluids (water, herbal tea, broth)\n• Apply warm compress\n• Try the BRAT diet (bananas, rice, applesauce, toast)\n• Avoid spicy/fatty foods, caffeine, alcohol\n• Ginger tea or peppermint tea for nausea\n• Small, frequent meals instead of large ones\n\n⚠️ See a doctor if: Severe pain, blood in stool, persistent vomiting, fever\n\nTake it easy on your stomach! 💙"),
        
        'back': ("💪 **Back Pain** 💪\n\n• Rest on a firm surface\n• Apply heat or ice (20 min on/off)\n• Gentle stretching (knee to chest, cat-cow)\n• Maintain good posture\n• Over-the-counter pain relief if appropriate\n• Sleep with pillow between knees (side sleeper) or under knees (back sleeper)\n• Stay active with gentle walking\n\n⚠️ See a doctor if: Pain down legs, numbness, loss of bladder control, fever\n\nGentle movement helps recovery! 💙"),
        
        'knee': ("🦵 **Knee Pain** 🦵\n\n**RICE Method:**\n• **R**est - avoid high-impact activities\n• **I**ce - 15-20 minutes every 2-3 hours\n• **C**ompression - wrap with elastic bandage if swollen\n• **E**levation - keep leg raised\n\n• Gentle range of motion exercises\n• Over-the-counter anti-inflammatory if appropriate\n• Strengthen surrounding muscles (quad sets, straight leg raises)\n\n⚠️ See a doctor if: Can't bear weight, severe swelling, joint locks or gives way\n\nRest that knee! 💙"),
        
        'ankle': ("🦶 **Ankle Pain** 🦶\n\n**RICE Method:**\n• **R**est - avoid walking on it (use crutches if needed)\n• **I**ce - 15-20 minutes every 2-3 hours\n• **C**ompression - wrap with elastic bandage\n• **E**levation - keep ankle above heart\n\n• Gentle ankle circles and alphabet writing (if not too painful)\n• Gradual weight-bearing as pain allows\n\n⚠️ See a doctor if: Can't stand, severe swelling, deformed ankle, numbness\n\nProtect that ankle! 💙"),
        
        'arm': ("💪 **Arm Pain** 💪\n\n• Rest the arm\n• Apply ice for inflammation\n• Gentle stretches (wrist flexors/extensors)\n• Over-the-counter pain relief\n• Avoid repetitive movements\n• Ergonomic adjustments if computer work\n\n⚠️ **Seek immediate care if:** Pain with chest pressure, shortness of breath (heart attack sign!)\n\nTake care of your arm! 💙"),
        
        'neck': ("🦒 **Neck Pain/Stiffness** 🦒\n\n• Gentle neck stretches (slowly! chin tucks, side bends)\n• Apply heat or warm shower\n• Good posture (don't look down at phone - text neck!)\n• Supportive pillow for sleeping (memory foam)\n• Take breaks from screens every 30 minutes\n• Ergonomic workstation setup\n\n⚠️ See a doctor if: Pain with fever, severe headache, numbness in arms, after fall/injury\n\nStretch gently! 💙"),
        
        'shoulder': ("💪 **Shoulder Pain** 💪\n\n• Rest and avoid overhead activities\n• Apply ice for 15-20 minutes\n• Gentle pendulum swings\n• Stretch slowly (cross-body stretch, doorway stretch)\n• Maintain good posture (don't hunch)\n• Sleep on opposite side or back\n\n⚠️ See a doctor if: Can't raise arm, severe pain at night, after injury\n\nBe gentle with that shoulder! 💙"),
        
        'hip': ("🦴 **Hip Pain** 🦴\n\n• Rest and avoid prolonged sitting\n• Apply heat or ice\n• Gentle stretching (knee to chest, figure-4 stretch)\n• Sleep with pillow between knees\n• Use a cane if needed for walking\n• Maintain healthy weight to reduce joint stress\n\n⚠️ See a doctor if: Can't bear weight, fever, redness, after fall\n\nProtect your hip! 💙"),
        
        'foot': ("🦶 **Foot Pain** 🦶\n\n• Rest and elevate\n• Apply ice to sore areas\n• Wear supportive shoes with good arch support\n• Gentle foot stretches (towel curls, marble pickup)\n• Roll a frozen water bottle under foot for plantar fasciitis\n• Avoid going barefoot on hard floors\n\n⚠️ See a doctor if: Can't walk, severe swelling, puncture wound, signs of infection\n\nGive your feet a break! 💙"),
        
        'tooth': ("🦷 **Tooth Pain** 🦷\n\n• Rinse with warm salt water (1 tsp salt in 8 oz water)\n• Apply cold compress to cheek\n• Over-the-counter pain relief\n• Avoid hot/cold/sweet foods\n• Clove oil can help (apply to cotton ball on area)\n• Soft foods only\n\n⚠️ **See a dentist ASAP!** Untreated tooth pain can become serious infection!\n\nMake that dentist appointment! 🦷"),
        
        'eye': ("👁️ **Eye Pain** 👁️\n\n• Rest eyes (close them for 5 minutes)\n• Use artificial tears if dry\n• Avoid bright lights\n• Remove contact lenses if wearing\n• Take screen breaks (20-20-20 rule: every 20 min, look 20 feet away for 20 sec)\n• Warm compress for styes\n\n⚠️ **Seek immediate care if:** Vision changes, severe pain, light sensitivity, eye injury, flashing lights\n\nProtect your vision! 👀")
    }
    
    # Find matching treatment
    for key in pain_treatments:
        if key in location_lower:
            user_mood = {'mood': f'{key} pain', 'score': -0.4}
            return pain_treatments[key]
    
    # Default response for unknown location
    user_mood = {'mood': 'pain', 'score': -0.4}
    return f"🩹 **Pain in your {location}** 🩹\n\nGeneral pain advice:\n• Rest the affected area\n• Apply ice for 15-20 minutes (first 24-48 hours)\n• Apply heat after 48 hours\n• Over-the-counter pain relief if appropriate\n• Gentle movement if not too painful\n• Listen to your body\n\n⚠️ See a doctor if pain is severe, persistent, or you're concerned\n\nTake care of yourself! 💙"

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
            flex-wrap: wrap;
            gap: 8px;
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
            font-family: inherit;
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
            font-size: 14px;
        }
        button:hover { transform: translateY(-1px); }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: #f1f1f1; }
        ::-webkit-scrollbar-thumb { background: #667eea; border-radius: 3px; }
        @media (max-width: 600px) {
            .bubble { max-width: 85%; font-size: 12px; }
            .header h1 { font-size: 20px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧠 MindMate</h1>
            <p>Your Complete Health Companion | Weather · Pain · Emotions · Physical Needs</p>
        </div>
        <div class="mood-bar">
            <span class="mood-label">Current Status:</span>
            <span class="mood-value" id="moodValue">Neutral</span>
        </div>
        <div class="messages" id="messages">
            <div class="message assistant">
                <div class="bubble">Hello! I'm MindMate 💙\n\nI can help with:\n🌡️ **Weather/Seasons** - hot, cold, winter, summer, rain, snow\n🩹 **Pain** - tell me "I feel pain" and I'll ask where\n😊 **Emotions** - angry, anxious, sad, happy\n🍎 **Physical needs** - hungry, tired\n\nWhat would you like help with today?</div>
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
                addMessage('Error connecting. Make sure the server is running.', 'assistant');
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
    print('=' * 60)
    print('🧠 MindMate - Complete Health Companion')
    print('📍 http://localhost:5000')
    print('=' * 60)
    print('💡 Try these examples:')
    print('   • "It\'s very hot today" - Summer/heat advice')
    print('   • "Cold weather makes me ache" - Winter tips')
    print('   • "I feel pain" then tell me where')
    print('   • "I\'m anxious about the storm" - Weather anxiety')
    print('=' * 60)
    server = HTTPServer(('localhost', 5000), MindMateHandler)
    server.serve_forever()
