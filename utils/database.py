"""
AyurVision AI+ - Database Utility Module
Handles SQLite database for users, scan history, and feedback
"""

import sqlite3
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "ayurvision.db")

# ─── Initialize Database ──────────────────────────────────────────────────────
def init_db():
    """Create all database tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Users table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT,
            language TEXT DEFAULT 'English',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Scan history table
    c.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            plant_name TEXT NOT NULL,
            confidence REAL NOT NULL,
            image_name TEXT,
            scan_date TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (username) REFERENCES users(username)
        )
    """)

    # Feedback table
    c.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            plant_name TEXT NOT NULL,
            predicted_plant TEXT,
            rating TEXT NOT NULL,
            comment TEXT,
            feedback_date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Chat history table
    c.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            chat_date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

# ─── User Authentication ───────────────────────────────────────────────────────
def hash_password(password: str) -> str:
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username: str, password: str, email: str = "") -> dict:
    """Register a new user. Returns success/error dict."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)",
            (username, hash_password(password), email)
        )
        conn.commit()
        return {"success": True, "message": "Registration successful!"}
    except sqlite3.IntegrityError:
        return {"success": False, "message": "Username already exists. Try a different one."}
    finally:
        conn.close()

def login_user(username: str, password: str) -> dict:
    """Authenticate user. Returns success/error dict with user data."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT username, email, language FROM users WHERE username=? AND password_hash=?",
        (username, hash_password(password))
    )
    user = c.fetchone()
    conn.close()
    if user:
        return {"success": True, "username": user[0], "email": user[1], "language": user[2]}
    return {"success": False, "message": "Invalid username or password."}

def update_language(username: str, language: str):
    """Update user preferred language."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET language=? WHERE username=?", (language, username))
    conn.commit()
    conn.close()

# ─── Scan History ─────────────────────────────────────────────────────────────
def save_scan(username: str, plant_name: str, confidence: float, image_name: str = ""):
    """Save a plant scan to history."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO scan_history (username, plant_name, confidence, image_name) VALUES (?, ?, ?, ?)",
        (username, plant_name, round(confidence, 4), image_name)
    )
    conn.commit()
    conn.close()

def get_scan_history(username: str) -> list:
    """Get all scan history for a user (most recent first)."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT plant_name, confidence, image_name, scan_date FROM scan_history WHERE username=? ORDER BY scan_date DESC LIMIT 50",
        (username,)
    )
    rows = c.fetchall()
    conn.close()
    return [{"plant_name": r[0], "confidence": r[1], "image_name": r[2], "scan_date": r[3]} for r in rows]

# ─── Feedback ─────────────────────────────────────────────────────────────────
def save_feedback(username: str, plant_name: str, predicted_plant: str, rating: str, comment: str = ""):
    """Save user feedback on a prediction."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO feedback (username, plant_name, predicted_plant, rating, comment) VALUES (?, ?, ?, ?, ?)",
        (username, plant_name, predicted_plant, rating, comment)
    )
    conn.commit()
    conn.close()

def get_all_feedback() -> list:
    """Get all feedback entries (for admin view)."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM feedback ORDER BY feedback_date DESC")
    rows = c.fetchall()
    conn.close()
    return rows

# ─── Chat History ─────────────────────────────────────────────────────────────
def save_chat(username: str, question: str, answer: str):
    """Save a chatbot Q&A pair."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO chat_history (username, question, answer) VALUES (?, ?, ?)",
        (username, question, answer)
    )
    conn.commit()
    conn.close()

def get_chat_history(username: str, limit: int = 20) -> list:
    """Get recent chat history for a user."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT question, answer, chat_date FROM chat_history WHERE username=? ORDER BY chat_date DESC LIMIT ?",
        (username, limit)
    )
    rows = c.fetchall()
    conn.close()
    return [{"question": r[0], "answer": r[1], "date": r[2]} for r in rows]

# Initialize DB on import
init_db()
