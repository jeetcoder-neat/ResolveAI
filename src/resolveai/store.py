"""Small SQLite conversation store for the local learning demo."""

import os
import sqlite3
from pathlib import Path


def database_path() -> Path:
    return Path(os.getenv("RESOLVEAI_DB_PATH", "resolveai.sqlite3"))


class ConversationStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or database_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER NOT NULL REFERENCES conversations(id),
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def create_conversation(self, customer_id: str) -> str:
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO conversations (customer_id) VALUES (?)", (customer_id,)
            )
            return str(cursor.lastrowid)

    def add_message(self, conversation_id: str, role: str, content: str) -> None:
        with self._connect() as connection:
            exists = connection.execute(
                "SELECT 1 FROM conversations WHERE id = ?", (conversation_id,)
            ).fetchone()
            if exists is None:
                raise KeyError(conversation_id)
            connection.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
                (conversation_id, role, content),
            )

    def get_messages(self, conversation_id: str, customer_id: str) -> list[dict[str, str]] | None:
        with self._connect() as connection:
            owned = connection.execute(
                "SELECT 1 FROM conversations WHERE id = ? AND customer_id = ?",
                (conversation_id, customer_id),
            ).fetchone()
            if owned is None:
                return None
            rows = connection.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id",
                (conversation_id,),
            ).fetchall()
            return [{"role": row["role"], "content": row["content"]} for row in rows]
