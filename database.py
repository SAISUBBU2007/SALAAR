import sqlite3
from config import Config

def get_db_connection():
    """Establishes an active communication thread with the SQLite file path."""
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Generates the mandatory database infrastructure tables if they do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. Master Player Profile Schema Architecture
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                faction TEXT DEFAULT NULL,
                level INTEGER DEFAULT 1,
                xp INTEGER DEFAULT 0,
                coins INTEGER DEFAULT 1000,
                gems INTEGER DEFAULT 50,
                throne_points INTEGER DEFAULT 0,
                reputation_points INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 2. Card Collection Inventory Bridge Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                card_id TEXT NOT NULL,
                quantity INTEGER DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')

        # 3. Active Battle Deck Configuration Table (Phase 5 Extension)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_decks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                card_id TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        conn.commit()
        print("Database initialized successfully with Phase 5 Deck structures.")
    except Exception as e:
        conn.rollback()
        print(f"Database initialization failed: {e}")
    finally:
        conn.close()