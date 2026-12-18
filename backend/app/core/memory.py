import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

class MemoryStore:
    """SQLite-backed short- and long-term agent memory.

    The prototype uses the Python standard-library SQLite driver. Database
    operations are intentionally small and local; a production deployment can
    replace this adapter with an async connection pool without changing agents.
    """
    def __init__(self, database_path: str = "data/factorymind.db") -> None:
        self.database_path = database_path

    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    async def initialize(self) -> None:
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT, agent TEXT NOT NULL,
                kind TEXT NOT NULL, content TEXT NOT NULL, metadata TEXT NOT NULL,
                created_at TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS incidents (
                id TEXT PRIMARY KEY, machine_id TEXT, severity TEXT, status TEXT,
                payload TEXT, created_at TEXT)""")

    async def remember(self, agent: str, content: str, kind: str = "observation",
                       metadata: dict | None = None) -> None:
        with self._connect() as db:
            db.execute("INSERT INTO memories(agent,kind,content,metadata,created_at) VALUES(?,?,?,?,?)",
                (agent, kind, content, json.dumps(metadata or {}), datetime.now(timezone.utc).isoformat()))

    async def recall(self, agent: str | None = None, limit: int = 30) -> list[dict]:
        with self._connect() as db:
            if agent:
                rows = db.execute("SELECT * FROM memories WHERE agent=? ORDER BY id DESC LIMIT ?", (agent, limit)).fetchall()
            else:
                rows = db.execute("SELECT * FROM memories ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) | {"metadata": json.loads(r["metadata"])} for r in rows]

    async def save_incident(self, incident_id: str, machine_id: str, severity: str,
                            status: str, payload: dict) -> None:
        with self._connect() as db:
            db.execute("INSERT OR REPLACE INTO incidents VALUES(?,?,?,?,?,?)",
                (incident_id, machine_id, severity, status, json.dumps(payload),
                 datetime.now(timezone.utc).isoformat()))

    async def list_incidents(self, limit: int = 100) -> list[dict]:
        with self._connect() as db:
            rows = db.execute("SELECT * FROM incidents ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) | {"payload": json.loads(r["payload"])} for r in rows]
