"""
SQLite-backed user settings storage.

Stores source/target language preferences per Telegram user_id.
"""
import sqlite3
import os
from typing import Optional

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "user_settings.db")

_CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS user_settings (
    user_id   INTEGER PRIMARY KEY,
    source_language TEXT NOT NULL DEFAULT 'en',
    target_language TEXT NOT NULL DEFAULT 'ru'
)
"""


def _connect() -> sqlite3.Connection:
    """Open DB connection, creating the data/ dir and table if needed."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(_CREATE_TABLE)
    conn.commit()
    return conn


def get_settings(user_id: int) -> Optional[dict]:
    """Return {source_language, target_language} or None if user has no record."""
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT source_language, target_language FROM user_settings WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        if row is None:
            return None
        return {"source_language": row[0], "target_language": row[1]}
    finally:
        conn.close()


def set_languages(user_id: int, source_language: str, target_language: str) -> None:
    """Upsert language pair for a user."""
    conn = _connect()
    try:
        conn.execute(
            """
            INSERT INTO user_settings (user_id, source_language, target_language)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                source_language = excluded.source_language,
                target_language = excluded.target_language
            """,
            (user_id, source_language, target_language),
        )
        conn.commit()
    finally:
        conn.close()
