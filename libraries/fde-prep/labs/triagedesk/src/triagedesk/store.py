import sqlite3
from pathlib import Path

from .models import Triage

SCHEMA = """CREATE TABLE IF NOT EXISTS triage(
  id TEXT PRIMARY KEY, category TEXT, priority TEXT, summary TEXT, needs_human INTEGER)"""


class Store:
    def __init__(self, path: str | Path = "data/tickets.db"):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute(SCHEMA)

    def save(self, t: Triage) -> None:
        self.db.execute(
            "INSERT OR REPLACE INTO triage VALUES (?,?,?,?,?)",
            (t.id, t.category, t.priority, t.summary, int(t.needs_human)),
        )
        self.db.commit()

    def stats(self) -> dict:
        rows = self.db.execute(
            "SELECT category, priority, COUNT(*) FROM triage GROUP BY category, priority"
        ).fetchall()
        out: dict = {"by_category": {}, "by_priority": {}}
        for cat, pri, n in rows:
            out["by_category"][cat] = out["by_category"].get(cat, 0) + n
            out["by_priority"][pri] = out["by_priority"].get(pri, 0) + n
        return out
