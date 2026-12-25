

import sqlite3
import uuid
from datetime import datetime

DB_NAME = "memory.db"


def connect():
    return sqlite3.connect(DB_NAME, timeout=30)


def setup():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS task_outputs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL UNIQUE,
                output TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (chat_id) REFERENCES chats(id)
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project TEXT NOT NULL,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                priority TEXT DEFAULT 'Medium',
                status TEXT DEFAULT 'Pending',
                created_at TEXT NOT NULL
            )
        """)
        # Preserve and migrate the old memory table.
        old_table = db.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name='memories'
        """).fetchone()

        if old_table:
            count = db.execute(
                "SELECT COUNT(*) FROM chat_messages"
            ).fetchone()[0]

            if count == 0:
                old_rows = db.execute("""
                    SELECT role, content FROM memories
                    ORDER BY id
                """).fetchall()

                if old_rows:
                    chat_id = str(uuid.uuid4())

                    db.execute("""
                        INSERT INTO chats VALUES (?, ?, ?)
                    """, (
                        chat_id,
                        "Previous conversation",
                        datetime.now().isoformat()
                    ))

                    for role, content in old_rows:
                        db.execute("""
                            INSERT INTO chat_messages
                            (chat_id, role, content, created_at)
                            VALUES (?, ?, ?, ?)
                        """, (
                            chat_id,
                            role,
                            content,
                            datetime.now().isoformat()
                        ))


def create_chat(title="New conversation"):
    chat_id = str(uuid.uuid4())

    with connect() as db:
        db.execute("""
            INSERT INTO chats (id, title, created_at)
            VALUES (?, ?, ?)
        """, (
            chat_id,
            title,
            datetime.now().isoformat()
        ))

    return chat_id


def get_chats():
    with connect() as db:
        rows = db.execute("""
            SELECT id, title, created_at
            FROM chats
            ORDER BY created_at DESC
        """).fetchall()

    return [
        {"id": row[0], "title": row[1], "created_at": row[2]}
        for row in rows
    ]


def save_memory(role, content, chat_id=None):
    if not chat_id:
        chats = get_chats()
        chat_id = chats[0]["id"] if chats else create_chat()

    with connect() as db:
        db.execute("""
            INSERT INTO chat_messages
            (chat_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            chat_id,
            role,
            content,
            datetime.now().isoformat()
        ))

        if role == "user":
            current_title = db.execute(
                "SELECT title FROM chats WHERE id=?",
                (chat_id,)
            ).fetchone()

            if current_title and current_title[0] == "New conversation":
                title = content[:45]
                db.execute(
                    "UPDATE chats SET title=? WHERE id=?",
                    (title, chat_id)
                )


def get_memories(limit=30, chat_id=None):
    if not chat_id:
        chats = get_chats()
        if not chats:
            return []
        chat_id = chats[0]["id"]

    with connect() as db:
        rows = db.execute("""
            SELECT role, content
            FROM chat_messages
            WHERE chat_id=?
            ORDER BY id DESC
            LIMIT ?
        """, (chat_id, limit)).fetchall()

    return [
        {"role": role, "content": content}
        for role, content in reversed(rows)
    ]


def clear_memory(chat_id=None):
    with connect() as db:
        if chat_id:
            db.execute(
                "DELETE FROM chat_messages WHERE chat_id=?",
                (chat_id,)
            )
        else:
            db.execute("DELETE FROM chat_messages")


def delete_chat(chat_id):
    with connect() as db:
        db.execute(
            "DELETE FROM chat_messages WHERE chat_id=?",
            (chat_id,)
        )
        db.execute(
            "DELETE FROM chats WHERE id=?",
            (chat_id,)
        )
def create_task(project, category, title,
                description="", priority="Medium"):

    with connect() as db:
        db.execute("""
            INSERT INTO tasks (
                project, category, title,
                description, priority, status, created_at
            )
            VALUES (?, ?, ?, ?, ?, 'Pending', ?)
        """, (
            project,
            category,
            title,
            description,
            priority,
            datetime.now().isoformat()
        ))


def get_tasks(project=None):

    with connect() as db:

        if project:
            rows = db.execute("""
                SELECT * FROM tasks
                WHERE project=?
                ORDER BY id
            """, (project,)).fetchall()
        else:
            rows = db.execute("""
                SELECT * FROM tasks
                ORDER BY id
            """).fetchall()

    return rows


def update_task_status(task_id, status):

    allowed = ["Pending", "In Progress", "Completed"]

    if status not in allowed:
        raise ValueError("Invalid task status")

    with connect() as db:
        db.execute("""
            UPDATE tasks
            SET status=?
            WHERE id=?
        """, (status, task_id))


def delete_task(task_id):

    with connect() as db:
        db.execute(
            "DELETE FROM tasks WHERE id=?",
            (task_id,)
        )
def save_task_output(task_id, output):

    with connect() as db:
        db.execute("""
            INSERT INTO task_outputs
            (task_id, output, created_at)
            VALUES (?, ?, ?)
            ON CONFLICT(task_id)
            DO UPDATE SET
                output=excluded.output,
                created_at=excluded.created_at
        """, (
            task_id,
            output,
            datetime.now().isoformat()
        ))


def get_task_output(task_id):

    with connect() as db:
        row = db.execute("""
            SELECT output
            FROM task_outputs
            WHERE task_id=?
        """, (task_id,)).fetchone()

    return row[0] if row else None
