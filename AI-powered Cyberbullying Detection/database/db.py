"""
database/db.py - SQLite database setup and helper functions
Creates and manages: users and messages tables
"""
import sqlite3
import os
from config import Config


def get_db_connection():
    """Return a new SQLite connection with row factory."""
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Access columns by name
    conn.execute("PRAGMA journal_mode=WAL")  # Improve concurrency
    return conn


def init_db():
    """Initialize the database and create tables if they don't exist."""
    # Ensure the database directory exists
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # ── Users Table ──────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    NOT NULL UNIQUE,
            email       TEXT    NOT NULL UNIQUE,
            password_hash TEXT  NOT NULL,
            is_admin    INTEGER NOT NULL DEFAULT 0,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """)
    
    # ── Messages Table ───────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id      INTEGER NOT NULL,
            text         TEXT    NOT NULL,
            prediction   TEXT    NOT NULL,
            confidence   REAL    NOT NULL,
            model_used   TEXT    NOT NULL DEFAULT 'tfidf',
            abusive_words TEXT   NOT NULL DEFAULT '[]',
            timestamp    TEXT    NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    conn.commit()
    conn.close()
    print("[DB] Database initialized successfully.")


def get_user_by_username(username: str):
    """Fetch a user row by username."""
    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return user


def get_user_by_id(user_id: int):
    """Fetch a user row by ID."""
    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return user


def create_user(username: str, email: str, password_hash: str, is_admin: bool = False):
    """Insert a new user and return their ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, email, password_hash, is_admin) VALUES (?, ?, ?, ?)",
        (username, email, password_hash, 1 if is_admin else 0)
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return user_id


def save_message(user_id: int, text: str, prediction: str, confidence: float,
                 model_used: str, abusive_words: list):
    """Save an analyzed message to the database."""
    import json
    conn = get_db_connection()
    conn.execute(
        """INSERT INTO messages (user_id, text, prediction, confidence, model_used, abusive_words)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (user_id, text, prediction, confidence, model_used, json.dumps(abusive_words))
    )
    conn.commit()
    conn.close()


def get_user_messages(user_id: int, limit: int = 50):
    """Fetch the most recent messages for a user."""
    conn = get_db_connection()
    rows = conn.execute(
        """SELECT * FROM messages WHERE user_id = ?
           ORDER BY timestamp DESC LIMIT ?""",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return rows


def get_user_analytics(user_id: int):
    """Return aggregate analytics for a user's messages."""
    conn = get_db_connection()
    
    # Count by prediction label
    counts = conn.execute(
        """SELECT prediction, COUNT(*) as count
           FROM messages WHERE user_id = ?
           GROUP BY prediction""",
        (user_id,)
    ).fetchall()
    
    # Total messages
    total = conn.execute(
        "SELECT COUNT(*) as total FROM messages WHERE user_id = ?",
        (user_id,)
    ).fetchone()
    
    conn.close()
    
    analytics = {row['prediction']: row['count'] for row in counts}
    analytics['total'] = total['total'] if total else 0
    return analytics


def get_all_messages_admin(limit: int = 200):
    """Admin: fetch all messages across all users with username."""
    conn = get_db_connection()
    rows = conn.execute(
        """SELECT m.*, u.username
           FROM messages m
           JOIN users u ON m.user_id = u.id
           ORDER BY m.timestamp DESC
           LIMIT ?""",
        (limit,)
    ).fetchall()
    conn.close()
    return rows
