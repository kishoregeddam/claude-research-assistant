from __future__ import annotations
import sqlite3
from pathlib import Path

class SessionStore:
    """User-scoped SDK session IDs and cumulative spend registry."""
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY, user_id TEXT NOT NULL,
                cumulative_cost_usd REAL NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")

    def _connect(self):
        return sqlite3.connect(self.path, timeout=10)

    def get(self, session_id: str, user_id: str):
        with self._connect() as db:
            row = db.execute("SELECT session_id,user_id,cumulative_cost_usd FROM sessions WHERE session_id=?",
                             (session_id,)).fetchone()
        if not row:
            raise KeyError("Unknown session ID.")
        if row[1].lower() != user_id.lower():
            raise PermissionError("Session belongs to a different user.")
        return {"session_id": row[0], "user_id": row[1], "cumulative_cost_usd": float(row[2])}

    def add_cost(self, session_id: str, amount: float) -> float:
        with self._connect() as db:
            db.execute("UPDATE sessions SET cumulative_cost_usd=cumulative_cost_usd+?,updated_at=CURRENT_TIMESTAMP WHERE session_id=?",
                       (max(0.0, amount), session_id))
            row = db.execute("SELECT cumulative_cost_usd FROM sessions WHERE session_id=?", (session_id,)).fetchone()
        if not row:
            raise KeyError("Cannot update an unknown session.")
        return float(row[0])

    def create(self, session_id: str, user_id: str):
        with self._connect() as db:
            db.execute("INSERT INTO sessions(session_id,user_id,cumulative_cost_usd) VALUES(?,?,0)",
                       (session_id, user_id.lower()))

    def list_for_user(self, user_id: str):
        with self._connect() as db:
            rows = db.execute("SELECT session_id,cumulative_cost_usd,created_at,updated_at FROM sessions WHERE user_id=? ORDER BY updated_at DESC",
                              (user_id.lower(),)).fetchall()
        return [{"session_id": r[0], "cumulative_cost_usd": float(r[1]), "created_at": r[2], "updated_at": r[3]} for r in rows]
