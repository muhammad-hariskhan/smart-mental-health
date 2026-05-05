from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import logging
from datetime import datetime
from model_manager import MentalHealthModel
from mood_analyzer import MoodAnalyzer
from crisis_resources import CrisisResources

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'
CORS(app)

model = MentalHealthModel()
mood_analyzer = MoodAnalyzer()
crisis_resources = CrisisResources()

chat_sessions = {}

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'model_loaded': True,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        session_id = data.get('session_id', 'default')
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        mood_data = mood_analyzer.get_mood_score(user_message)
        
        is_crisis, crisis_keywords = crisis_resources.check_crisis_keywords(user_message)
        
        if is_crisis:
            return jsonify({
                'response': "I'm concerned about what you're sharing. Your safety is the most important thing right now. Please reach out to these immediate resources:",
                'is_crisis': True,
                'crisis_resources': crisis_resources.get_immediate_resources(),
                'mood_analysis': mood_data,
                'timestamp': datetime.now().isoformat()
            })
        
        ai_response = model.generate_response(user_message, mood_data)
        
        if session_id not in chat_sessions:
            chat_sessions[session_id] = []
        
        chat_sessions[session_id].append({
            'user': user_message,
            'assistant': ai_response,
            'mood': mood_data,
            'timestamp': datetime.now().isoformat()
        })
        
        if len(chat_sessions[session_id]) > 20:
            chat_sessions[session_id] = chat_sessions[session_id][-20:]
        
        return jsonify({
            'response': ai_response,
            'is_crisis': False,
            'mood_analysis': mood_data,
            'resources': crisis_resources.get_general_resources()[:2],
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/mood-tracking', methods=['POST'])
def track_mood():
    try:
        data = request.json
        user_message = data.get('message', '')
        session_id = data.get('session_id', 'default')
        
        mood_data = mood_analyzer.get_mood_score(user_message)
        
        return jsonify({
            'mood_analysis': mood_data,
            'message': "Thank you for sharing. Your mood has been tracked.",
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in mood tracking: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/resources', methods=['GET'])
def get_resources():
    resource_type = request.args.get('type', 'all')
    
    if resource_type == 'crisis':
        resources = crisis_resources.get_immediate_resources()
    elif resource_type == 'general':
        resources = crisis_resources.get_general_resources()
    else:
        resources = crisis_resources.get_all_resources()
    
    return jsonify({
        'resources': resources,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/chat-history', methods=['GET'])
def get_chat_history():
    session_id = request.args.get('session_id', 'default')
    history = chat_sessions.get(session_id, [])
    
    sanitized_history = []
    for entry in history[-10:]:
        sanitized_history.append({
            'user': entry['user'],
            'assistant': entry['assistant'],
            'timestamp': entry['timestamp']
        })
    
    return jsonify({
        'history': sanitized_history,
        'session_id': session_id
    })

@app.route('/clear-history', methods=['POST'])
def clear_history():
    session_id = request.json.get('session_id', 'default')
    if session_id in chat_sessions:
        chat_sessions[session_id] = []
    return jsonify({'message': 'History cleared successfully'})

if __name__ == '__main__':
    print("=" * 50)
    print("🧠 MindMate Mental Health Companion")
    print("=" * 50)
    print(f"Server running on: http://localhost:5000")
    print(f"Health check: http://localhost:5000/health")
    print("Press CTRL+C to stop the server")
    print("=" * 50)
    app.run(debug=True, port=5000, host='0.0.0.0')
