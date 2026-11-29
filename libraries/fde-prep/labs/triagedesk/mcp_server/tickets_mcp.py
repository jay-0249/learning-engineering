"""A tiny MCP server exposing the TriageDesk database to Claude (read-only).

Run: uv run python mcp_server/tickets_mcp.py   (stdio transport)
"""
import sqlite3
from pathlib import Path

from mcp.server.mcpserver import MCPServer  # mcp>=2 (was FastMCP in 1.x)

DB = Path(__file__).resolve().parents[1] / "data" / "tickets.db"
mcp = MCPServer("tickets")


def _rows(sql: str, args: tuple = ()) -> list[tuple]:
    if not DB.exists():
        return []
    with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as db:
        return db.execute(sql, args).fetchall()


@mcp.tool()
def ticket_stats() -> dict:
    """Counts of triaged tickets by category and priority."""
    out: dict = {"by_category": {}, "by_priority": {}}
    for cat, pri, n in _rows("SELECT category, priority, COUNT(*) FROM triage GROUP BY 1, 2"):
        out["by_category"][cat] = out["by_category"].get(cat, 0) + n
        out["by_priority"][pri] = out["by_priority"].get(pri, 0) + n
    return out


@mcp.tool()
def tickets_needing_human(limit: int = 10) -> list[dict]:
    """Most recent tickets flagged needs_human, newest first (by rowid)."""
    rows = _rows("SELECT id, category, priority, summary FROM triage WHERE needs_human=1 "
                 "ORDER BY rowid DESC LIMIT ?", (min(limit, 50),))
    return [dict(zip(("id", "category", "priority", "summary"), r)) for r in rows]


if __name__ == "__main__":
    mcp.run()
