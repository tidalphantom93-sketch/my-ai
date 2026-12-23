
import sqlite3

DB_NAME = "memory.db"

def setup():
    with sqlite3.connect(DB_NAME) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL
            )
        """)

def save_memory(role, content):
    with sqlite3.connect(DB_NAME) as db:
        db.execute(
            "INSERT INTO memories (role, content) VALUES (?, ?)",
            (role, content)
        )

def get_memories(limit=30):
    with sqlite3.connect(DB_NAME) as db:
        rows = db.execute(
            "SELECT role, content FROM memories "
            "ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()

    return [
        {"role": role, "content": content}
        for role, content in reversed(rows)
    ]

def clear_memory():
    with sqlite3.connect(DB_NAME) as db:
        db.execute("DELETE FROM memories")
