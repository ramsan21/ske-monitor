from flask import Flask, render_template, request, jsonify
from datetime import datetime
import json
import os

app = Flask(__name__)

# Store messages in a JSON file
MESSAGES_FILE = 'messages.json'

def load_messages():
    """Load messages from file"""
    if os.path.exists(MESSAGES_FILE):
        with open(MESSAGES_FILE, 'r') as f:
            return json.load(f)
    return []

def save_messages(messages):
    """Save messages to file"""
    with open(MESSAGES_FILE, 'w') as f:
        json.dump(messages, f, indent=2)

def get_time_string():
    """Get current time in HH:MM format"""
    return datetime.now().strftime("%H:%M")

@app.route('/')
def index():
    """Render the chat page"""
    return render_template('index.html')

@app.route('/api/messages', methods=['GET'])
def get_messages():
    """Get all messages"""
    messages = load_messages()
    return jsonify(messages)

@app.route('/api/send', methods=['POST'])
def send_message():
    """Save a new message"""
    data = request.get_json()

    if not data or 'message' not in data:
        return jsonify({'error': 'Invalid message'}), 400

    message_text = data['message'].strip()

    if not message_text:
        return jsonify({'error': 'Message cannot be empty'}), 400

    # Create message object
    new_message = {
        'id': len(load_messages()) + 1,
        'text': message_text,
        'timestamp': get_time_string(),
        'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # Load existing messages, add new one, save
    messages = load_messages()
    messages.append(new_message)
    save_messages(messages)

    return jsonify(new_message), 201

@app.route('/api/clear', methods=['DELETE'])
def clear_messages():
    """Clear all messages"""
    save_messages([])
    return jsonify({'message': 'All messages cleared'}), 200

if __name__ == '__main__':
    print("Starting Chat Application...")
    print("Open your browser and go to: http://localhost:5000")
    app.run(debug=True, host='localhost', port=5000)
