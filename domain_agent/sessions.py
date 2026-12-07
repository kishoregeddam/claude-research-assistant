"""SQLite persistence for SDK session IDs and spend accounting."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class SessionStore:
    def __init__(self, database_path: str):
        self.path = Path(database_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS sessions (session_key TEXT PRIMARY KEY, sdk_session_id TEXT, cumulative_cost_usd REAL NOT NULL DEFAULT 0, cumulative_input_tokens INTEGER NOT NULL DEFAULT 0, cumulative_output_tokens INTEGER NOT NULL DEFAULT 0, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
            db.commit()

    def _connect(self):
        return sqlite3.connect(self.path)

    def get(self, key: str) -> dict[str, Any]:
        with self._connect() as db:
            row = db.execute("SELECT sdk_session_id,cumulative_cost_usd,cumulative_input_tokens,cumulative_output_tokens FROM sessions WHERE session_key=?", (key,)).fetchone()
        if not row:
            return {"sdk_session_id": None, "cost": 0.0, "input_tokens": 0, "output_tokens": 0}
        return {"sdk_session_id": row[0], "cost": row[1], "input_tokens": row[2], "output_tokens": row[3]}

    def save(self, key: str, sdk_session_id: str | None, cost: float, input_tokens: int, output_tokens: int) -> None:
        with self._connect() as db:
            db.execute("INSERT INTO sessions(session_key,sdk_session_id,cumulative_cost_usd,cumulative_input_tokens,cumulative_output_tokens,updated_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP) ON CONFLICT(session_key) DO UPDATE SET sdk_session_id=COALESCE(excluded.sdk_session_id,sessions.sdk_session_id), cumulative_cost_usd=sessions.cumulative_cost_usd+excluded.cumulative_cost_usd, cumulative_input_tokens=sessions.cumulative_input_tokens+excluded.cumulative_input_tokens, cumulative_output_tokens=sessions.cumulative_output_tokens+excluded.cumulative_output_tokens, updated_at=CURRENT_TIMESTAMP", (key, sdk_session_id, cost, input_tokens, output_tokens))
            db.commit()
