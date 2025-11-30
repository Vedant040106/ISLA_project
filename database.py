import sqlite3

# Configuration
DB_NAME = "isla_gamified.db"

def get_db_connection():
    """
    Establishes a connection to the SQLite database.
    
    Returns:
        sqlite3.Connection: Active database connection.
    """
    conn = sqlite3.connect(DB_NAME)
    # CONFIGURATION: Use 'sqlite3.Row' to allow accessing columns by name 
    # (e.g., row['username']) instead of index (row[0]). This improves code readability.
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """
    Initializes the database schema.
    Creates tables for Users, Learning Profiles, Quiz History, and Flashcards
    if they do not already exist.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # --- TABLE 1: USERS ---
    # Stores core user identity and gamification stats (XP, Level, Streak).
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        xp INTEGER DEFAULT 0,
        level INTEGER DEFAULT 1,
        streak_days INTEGER DEFAULT 0,
        avatar_id TEXT DEFAULT 'rookie',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # --- TABLE 2: LEARNING PROFILE ---
    # Stores the Adaptive Engine's data. 
    # Used to track user preferences and weak areas for the Recommendation Agent.
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS learning_profile (
        user_id INTEGER,
        preferred_difficulty TEXT DEFAULT 'Beginner',
        weak_topics TEXT,
        strong_topics TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')

    # --- TABLE 3: QUIZ HISTORY ---
    # The core dataset for Analytics.
    # Tracks every single question attempt to visualize progress over time.
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS quiz_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        subject TEXT,
        question TEXT,
        user_answer TEXT,
        correct_answer TEXT,
        is_correct BOOLEAN,
        score_awarded INTEGER,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')
    
    # --- TABLE 4: MEMORY STORE ---
    # Stores long-term memory for the AI Agents (Sentiment snapshots, key facts).
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS memory_store (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        key_fact TEXT,
        sentiment_snapshot TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')

    # --- TABLE 5: FLASHCARDS ---
    # Stores AI-generated study cards for the Spaced Repetition system.
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS flashcards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        topic TEXT,
        front TEXT,
        back TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')

    conn.commit()
    conn.close()
    print(f"✅ Database {DB_NAME} initialized successfully.")

# ==============================================================================
#  HELPER FUNCTIONS (Data Access Layer)
# ==============================================================================

def get_user_stats(user_id=1):
    """
    Fetches the current gamification stats (XP, Level) for the UI sidebar.
    Creates a default user if one does not exist.
    """
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    
    # ONBOARDING LOGIC: Auto-create a user profile on first run
    if not user:
        conn.execute('INSERT INTO users (id, username, xp, level) VALUES (?, ?, ?, ?)', (1, 'Student', 0, 1))
        conn.commit()
        user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    
    conn.close()
    return dict(user)

def update_user_xp(user_id, xp_gained):
    """
    Updates user XP and handles 'Level Up' logic.
    
    Args:
        user_id (int): The target user.
        xp_gained (int): Amount of XP to add.
        
    Returns:
        dict: The new level and total XP.
    """
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    
    new_xp = user['xp'] + xp_gained
    # SCALING LOGIC: Simple linear progression (100 XP per level)
    new_level = 1 + (new_xp // 100) 
    
    conn.execute('UPDATE users SET xp = ?, level = ? WHERE id = ?', (new_xp, new_level, user_id))
    conn.commit()
    conn.close()
    return {"level": new_level, "total_xp": new_xp}

def log_quiz_attempt(user_id, topic, question, user_ans, correct_ans, is_correct, score):
    """
    Logs a completed quiz question to the history table.
    Essential for generating the 'Weak Areas' chart in the dashboard.
    """
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO quiz_history (user_id, subject, question, user_answer, correct_answer, is_correct, score_awarded)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, topic, question, user_ans, correct_ans, is_correct, score))
    conn.commit()
    conn.close()

def get_analytics_data(user_id=1):
    """
    Aggregates raw history data into visualizable metrics for Chart.js.
    
    Returns:
        dict: Contains 'weak_areas' (Pie Chart data) and 'activity' (Line Chart data).
    """
    conn = get_db_connection()
    
    # METRIC 1: Weak Areas
    # Counts incorrect answers grouped by subject to identify knowledge gaps.
    weak_areas = conn.execute('''
        SELECT subject, COUNT(*) as mistake_count 
        FROM quiz_history 
        WHERE is_correct = 0 
        GROUP BY subject 
    ''').fetchall()
    
    # METRIC 2: Study Consistency
    # Counts questions answered per day over the last 7 active days.
    activity = conn.execute('''
        SELECT date(timestamp) as study_date, COUNT(*) as questions
        FROM quiz_history
        GROUP BY date(timestamp)
        ORDER BY date(timestamp) ASC
        LIMIT 7
    ''').fetchall()
    
    conn.close()
    
    return {
        "weak_areas": {row['subject']: row['mistake_count'] for row in weak_areas},
        "activity": {row['study_date']: row['questions'] for row in activity}
    }

def save_flashcard(user_id, topic, front, back):
    """Saves an AI-generated flashcard to the database."""
    conn = get_db_connection()
    conn.execute('INSERT INTO flashcards (user_id, topic, front, back) VALUES (?, ?, ?, ?)', 
                 (user_id, topic, front, back))
    conn.commit()
    conn.close()

def get_flashcards(user_id=1):
    """Retrieves all flashcards for a user, newest first."""
    conn = get_db_connection()
    cards = conn.execute('SELECT * FROM flashcards WHERE user_id = ? ORDER BY id DESC', (user_id,)).fetchall()
    conn.close()
    return [dict(c) for c in cards]

if __name__ == "__main__":
    init_db()