"""
memory.py
---------
Lightweight persistence layer for the app.

Phase 1: plain SQLite tables for chat history + user profile/state.
Phase 2 hook: this module is intentionally the *only* place that talks to
the database, so swapping SQLite for a hosted DB, or adding a FAISS vector
store alongside it, only requires editing this file. See `VectorMemoryStub`
at the bottom for the Phase 2 extension point.
"""

import sqlite3
import json
import os
from datetime import datetime
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "app_memory.db")


def _ensure_data_dir():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


@contextmanager
def get_conn():
    _ensure_data_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                session_id TEXT PRIMARY KEY,
                name TEXT,
                level TEXT,
                goal TEXT,
                hours_per_week INTEGER,
                quiz_score INTEGER,
                quiz_total INTEGER,
                updated_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS study_plan (
                session_id TEXT PRIMARY KEY,
                plan_json TEXT,
                updated_at TEXT
            )
        """)


# ---------- Chat history ----------

def save_message(session_id: str, role: str, content: str):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO chat_history (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (session_id, role, content, datetime.utcnow().isoformat()),
        )


def get_chat_history(session_id: str, limit: int = 200):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT role, content, created_at FROM chat_history WHERE session_id = ? ORDER BY id ASC LIMIT ?",
            (session_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def clear_chat_history(session_id: str):
    with get_conn() as conn:
        conn.execute("DELETE FROM chat_history WHERE session_id = ?", (session_id,))


# ---------- User profile ----------

def save_profile(session_id: str, **fields):
    existing = get_profile(session_id) or {}
    existing.update(fields)
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO user_profile (session_id, name, level, goal, hours_per_week, quiz_score, quiz_total, updated_at)
            VALUES (:session_id, :name, :level, :goal, :hours_per_week, :quiz_score, :quiz_total, :updated_at)
            ON CONFLICT(session_id) DO UPDATE SET
                name=excluded.name,
                level=excluded.level,
                goal=excluded.goal,
                hours_per_week=excluded.hours_per_week,
                quiz_score=excluded.quiz_score,
                quiz_total=excluded.quiz_total,
                updated_at=excluded.updated_at
            """,
            {
                "session_id": session_id,
                "name": existing.get("name"),
                "level": existing.get("level"),
                "goal": existing.get("goal"),
                "hours_per_week": existing.get("hours_per_week"),
                "quiz_score": existing.get("quiz_score"),
                "quiz_total": existing.get("quiz_total"),
                "updated_at": datetime.utcnow().isoformat(),
            },
        )


def get_profile(session_id: str):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM user_profile WHERE session_id = ?", (session_id,)
        ).fetchone()
    return dict(row) if row else None


# ---------- Study plan ----------

def save_study_plan(session_id: str, plan: dict):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO study_plan (session_id, plan_json, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE SET plan_json=excluded.plan_json, updated_at=excluded.updated_at
            """,
            (session_id, json.dumps(plan), datetime.utcnow().isoformat()),
        )


def get_study_plan(session_id: str):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT plan_json FROM study_plan WHERE session_id = ?", (session_id,)
        ).fetchone()
    return json.loads(row["plan_json"]) if row else None


# ---------- Phase 2 extension point ----------

class VectorMemoryStub:
    """
    Placeholder for Phase 2 FAISS-backed long-term memory.

    Planned interface (not implemented in Phase 1):
        add(text: str, metadata: dict) -> None
        search(query: str, k: int = 5) -> list[dict]

    In Phase 2 this will embed chat messages / roadmap notes with an
    embedding model and store vectors in a local FAISS index, enabling
    semantic recall ("what did we say about RAG last week?") instead of
    the simple chronological recall used in Phase 1.
    """

    def add(self, text: str, metadata: dict):
        raise NotImplementedError("FAISS vector memory arrives in Phase 2")

    def search(self, query: str, k: int = 5):
        raise NotImplementedError("FAISS vector memory arrives in Phase 2")
