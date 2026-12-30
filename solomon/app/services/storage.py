"""SQLite persistence for purchase intents (stdlib only, no extra deps)."""
import os
import sqlite3
import threading
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_DB = os.path.join(BASE_DIR, "instance", "solomon.db")

_lock = threading.Lock()


def _connect(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS purchase_intents (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               tier TEXT NOT NULL,
               email TEXT NOT NULL,
               created_at TEXT NOT NULL)"""
    )
    conn.commit()
    return conn


class IntentStore:
    def __init__(self, path=None):
        self.path = path or os.environ.get("SOLOMON_DB", DEFAULT_DB)
        self.conn = _connect(self.path)

    def add(self, tier, email):
        created = datetime.now(timezone.utc).isoformat()
        with _lock:
            cur = self.conn.execute(
                "INSERT INTO purchase_intents (tier, email, created_at) VALUES (?, ?, ?)",
                (tier, email, created),
            )
            self.conn.commit()
            return {"id": cur.lastrowid, "tier": tier, "email": email, "at": created}

    def list(self, limit=200):
        with _lock:
            rows = self.conn.execute(
                "SELECT id, tier, email, created_at AS at FROM purchase_intents "
                "ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    def count(self):
        with _lock:
            return self.conn.execute("SELECT COUNT(*) FROM purchase_intents").fetchone()[0]
