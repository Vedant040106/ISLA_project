from dotenv import load_dotenv
load_dotenv(override=True)  # Load .env file with override to ensure new keys apply

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

# Import Database Managers
# FIX: Added 'get_db_connection' to imports to prevent NameError in submit_exam
from database import init_db, get_analytics_data, get_user_stats, get_db_connection

# Import Agents & Services
from agents.orchestrator import Orchestrator
from agents.llm_service import LLMService

# Initialize Flask Application
app = Flask(__name__)
CORS(app) # Enable Cross-Origin Resource Sharing for API calls

# --- SYSTEM INITIALIZATION ---
# 1. Spin up the Multi-Agent Orchestrator (The Brain)
orchestrator = Orchestrator()

# 2. Initialize SQLite Database (The Memory)
with app.app_context():
    init_db()

# --- WEB ROUTES (Frontend) ---

@app.route('/')
def index():
    """Renders the Main Learning Interface (Chat + Sidebar)."""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Renders the Analytics Dashboard with Charts."""
    return render_template('dashboard.html')

@app.route('/exam')
def exam_page():
    """Renders the Mock Exam Mode."""
    return render_template('exam.html')

# --- API ROUTES (Backend Logic) ---

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Main communication endpoint.
    Receives user text -> Sends to Orchestrator -> Returns Agent Response.
    """
    data = request.json
    response = orchestrator.process_message(data)
    return jsonify(response)

@app.route('/api/user/stats', methods=['GET'])
def get_stats():
    """Fetches real-time XP, Level, and Streak for the sidebar."""
    stats = get_user_stats(user_id=1)
    return jsonify(stats)

@app.route('/api/user/analytics')
def analytics():
    """Fetches historical data for the Dashboard charts."""
    data = get_analytics_data(user_id=1)
    return jsonify(data)

@app.route('/api/sentiment', methods=['POST'])
def sentiment():
    """
    Dedicated lightweight endpoint for live-typing emotion detection.
    Uses TextBlob to avoid hitting the LLM API limit.
    """
    data = request.json
    text = data.get('text', '')
    
    # Initialize EmotionAgent locally to analyze the text
    from agents.emotion_agent import EmotionAgent
    emotion_agent = EmotionAgent()
    result = emotion_agent.analyze_sentiment(text)
    
    return jsonify({"mood": result["mood"]})

# --- EXAM MODE API ---

@app.route('/api/exam/generate', methods=['POST'])
def generate_exam():
    """
    Generates a full batch of 5-10 questions for the Mock Exam.
    Directly calls LLMService to save time (bypassing the chat orchestrator).
    """
    data = request.json
    topic = data.get('topic', 'General')
    llm = LLMService()
    questions = llm.generate_exam_batch(topic, count=5)
    return jsonify(questions)

@app.route('/api/exam/submit', methods=['POST'])
def submit_exam():
    """
    Grades the entire exam, saves results to history, and awards bulk XP.
    Expected Input: { "answers": [ {"q": "...", "user": "...", "correct": "..."}, ... ] }
    """
    data = request.json
    answers = data.get('answers', [])
    score = 0
    total = len(answers)
    details = []
    
    # Open DB connection for batch logging
    conn = get_db_connection()
    
    for item in answers:
        is_correct = item['user'] == item['correct']
        if is_correct: score += 1
        
        details.append({
            "question": item['q'],
            "user": item['user'],
            "correct": item['correct'],
            "is_correct": is_correct
        })
        
        # Log every question to history so the Analytics Dashboard stays accurate
        conn.execute('''
            INSERT INTO quiz_history (user_id, subject, question, user_answer, correct_answer, is_correct, score_awarded)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (1, data.get('topic'), item['q'], item['user'], item['correct'], is_correct, 20 if is_correct else 0))
    
    # Award Bonus XP (20 XP per correct answer)
    # Using raw SQL here for efficiency
    conn.execute('UPDATE users SET xp = xp + ? WHERE id = 1', (score * 20,))
    conn.commit()
    conn.close()
    
    return jsonify({"score": score, "total": total, "details": details})

if __name__ == '__main__':
    # Start the server in Debug mode for easier testing
    app.run(debug=True, port=5000)