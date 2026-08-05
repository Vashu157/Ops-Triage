"""
ticketing_db.py — Standalone SQLite data layer for the MCP ticketing server.

Intentionally has NO dependency on backend/ so the MCP server is fully
portable and can be tested in isolation (e.g. with Claude Desktop).

Uses the same ops_triage.db file as the FastAPI backend when both are
run from the same project root, so changes are immediately reflected
across both interfaces.
"""

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

# ---------------------------------------------------------------------------
# DB path — defaults to ops_triage.db in project root
# ---------------------------------------------------------------------------
_DEFAULT_DB = Path(__file__).parent.parent / "ops_triage.db"
DB_PATH = os.getenv("DATABASE_URL") or os.getenv("DATABASE_PATH", str(_DEFAULT_DB))

# Shared connection used only when DB_PATH == ":memory:" so that all callers
# see the same in-memory database (each sqlite3.connect(":memory:") creates
# a brand-new, empty database otherwise).
_MEMORY_CONN: sqlite3.Connection | None = None

def _get_memory_conn() -> sqlite3.Connection:
    global _MEMORY_CONN
    if _MEMORY_CONN is None:
        _MEMORY_CONN = sqlite3.connect(":memory:", check_same_thread=False)
        _MEMORY_CONN.row_factory = sqlite3.Row
    return _MEMORY_CONN

class PostgresCursorWrapper:
    """Wrapper to make psycopg2 DictCursor behave a bit like sqlite3 cursor for these specific queries."""
    def __init__(self, cursor):
        self.cursor = cursor
        
    def execute(self, query, params=None):
        if params is not None:
            query = query.replace('?', '%s')
        self.cursor.execute(query, params)
        return self

    def fetchone(self):
        return self.cursor.fetchone()

    def fetchall(self):
        return self.cursor.fetchall()

    @property
    def lastrowid(self):
        # We need to use RETURNING id in INSERT for Postgres instead of lastrowid,
        # but since we can't easily change the insert query structure generically,
        # we will handle lastrowid differently. Wait, actually, let's just make the INSERT query use RETURNING id.
        return None


@contextmanager
def _get_conn():
    """Yield a connection/cursor wrapper."""
    import ticketing_db as _self
    path = _self.DB_PATH

    if path.startswith("postgres"):
        import psycopg2
        from psycopg2.extras import DictCursor
        conn = psycopg2.connect(path)
        try:
            with conn.cursor(cursor_factory=DictCursor) as cur:
                yield PostgresCursorWrapper(cur)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    elif path == ":memory:":
        conn = _get_memory_conn()
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
    else:
        # SQLite fallback if path is something like sqlite:///...
        if path.startswith("sqlite:///"):
            path = path.replace("sqlite:///", "")
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

def _row_to_dict(row: Any) -> dict[str, Any]:
    """Convert a sqlite3.Row or psycopg2 DictRow to a plain dict."""
    return dict(row)


# ---------------------------------------------------------------------------
# Bootstrap — create tables if this DB is brand new
# ---------------------------------------------------------------------------

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tickets (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT NOT NULL,
    category    TEXT NOT NULL DEFAULT 'unknown',
    priority    TEXT NOT NULL DEFAULT 'medium',
    status      TEXT NOT NULL DEFAULT 'open',
    resolution  TEXT,
    assignee    TEXT,
    tags        TEXT,
    created_at  TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS incoming_requests (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_input   TEXT NOT NULL,
    source      TEXT NOT NULL DEFAULT 'api',
    status      TEXT NOT NULL DEFAULT 'pending',
    ticket_id   INTEGER REFERENCES tickets(id),
    created_at  TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS agent_decisions (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id     INTEGER NOT NULL REFERENCES incoming_requests(id),
    agent_name     TEXT NOT NULL,
    decision       TEXT,
    confidence     REAL,
    retrieved_docs TEXT,
    tool_calls     TEXT,
    escalated      INTEGER NOT NULL DEFAULT 0,
    duration_ms    INTEGER,
    created_at     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id  INTEGER NOT NULL REFERENCES incoming_requests(id),
    event_type  TEXT NOT NULL,
    details     TEXT,
    actor       TEXT,
    created_at  TEXT NOT NULL
);
"""


def ensure_schema():
    """Create tables if they don't exist (idempotent)."""
    with _get_conn() as conn:
        if isinstance(conn, PostgresCursorWrapper):
            # Postgres execute script (just execute the whole string)
            conn.execute(SCHEMA_SQL.replace("AUTOINCREMENT", "SERIAL").replace("INTEGER PRIMARY KEY SERIAL", "SERIAL PRIMARY KEY"))
        else:
            conn.executescript(SCHEMA_SQL)


# ---------------------------------------------------------------------------
# Tool implementations
# ---------------------------------------------------------------------------

def create_ticket(
    title: str,
    description: str,
    category: str = "unknown",
    priority: str = "medium",
    assignee: Optional[str] = None,
    tags: Optional[str] = None,
) -> dict[str, Any]:
    """
    Create a new ticket.

    Returns the full ticket record including the auto-assigned ID.
    """
    now = datetime.utcnow().isoformat()
    with _get_conn() as conn:
        if isinstance(conn, PostgresCursorWrapper):
            cur = conn.execute(
                """INSERT INTO tickets
                   (title, description, category, priority, status, assignee, tags, created_at, updated_at)
                   VALUES (?, ?, ?, ?, 'open', ?, ?, ?, ?) RETURNING id""",
                (title, description, category, priority, assignee, tags, now, now),
            )
            ticket_id = cur.fetchone()[0]
        else:
            cur = conn.execute(
                """INSERT INTO tickets
                   (title, description, category, priority, status, assignee, tags, created_at, updated_at)
                   VALUES (?, ?, ?, ?, 'open', ?, ?, ?, ?)""",
                (title, description, category, priority, assignee, tags, now, now),
            )
            ticket_id = cur.lastrowid
            
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return _row_to_dict(row)


def get_ticket(ticket_id: int) -> Optional[dict[str, Any]]:
    """Fetch a single ticket by ID. Returns None if not found."""
    with _get_conn() as conn:
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return _row_to_dict(row) if row else None


def update_ticket(
    ticket_id: int,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assignee: Optional[str] = None,
    notes: Optional[str] = None,
    tags: Optional[str] = None,
) -> dict[str, Any]:
    """
    Update mutable fields of a ticket.

    'notes' is appended to the ticket description (acts as a work log).
    Only provided (non-None) fields are changed.
    """
    ticket = get_ticket(ticket_id)
    if ticket is None:
        raise ValueError(f"Ticket {ticket_id} not found")

    updates: dict[str, Any] = {"updated_at": datetime.utcnow().isoformat()}
    if status is not None:
        updates["status"] = status
    if priority is not None:
        updates["priority"] = priority
    if assignee is not None:
        updates["assignee"] = assignee
    if tags is not None:
        updates["tags"] = tags
    if notes:
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
        updates["description"] = ticket["description"] + f"\n\n[{timestamp}] {notes}"

    set_clause = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [ticket_id]

    with _get_conn() as conn:
        conn.execute(f"UPDATE tickets SET {set_clause} WHERE id = ?", values)
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return _row_to_dict(row)


def close_ticket(ticket_id: int, resolution: str) -> dict[str, Any]:
    """
    Close a ticket with a resolution summary.

    Sets status='closed' and records the resolution text.
    """
    ticket = get_ticket(ticket_id)
    if ticket is None:
        raise ValueError(f"Ticket {ticket_id} not found")

    now = datetime.utcnow().isoformat()
    with _get_conn() as conn:
        conn.execute(
            "UPDATE tickets SET status='closed', resolution=?, updated_at=? WHERE id=?",
            (resolution, now, ticket_id),
        )
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return _row_to_dict(row)


def list_tickets(
    status: Optional[str] = None,
    category: Optional[str] = None,
    priority: Optional[str] = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """
    List tickets with optional filters.

    Returns newest-first, up to `limit` results.
    """
    query = "SELECT * FROM tickets WHERE 1=1"
    params: list[Any] = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if category:
        query += " AND category = ?"
        params.append(category)
    if priority:
        query += " AND priority = ?"
        params.append(priority)
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)

    with _get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(r) for r in rows]


def search_tickets(query_text: str, limit: int = 10) -> list[dict[str, Any]]:
    """
    Full-text search across ticket title, description, and tags.

    Uses SQLite LIKE for portability (no FTS5 extension required).
    """
    like = f"%{query_text}%"
    sql = """
        SELECT * FROM tickets
        WHERE title LIKE ?
           OR description LIKE ?
           OR tags LIKE ?
        ORDER BY created_at DESC
        LIMIT ?
    """
    with _get_conn() as conn:
        rows = conn.execute(sql, (like, like, like, limit)).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_stats() -> dict[str, Any]:
    """
    Return aggregate statistics across all tickets.

    Useful for the dashboard metrics bar and supervisor agent.
    """
    sql = """
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN status='open' THEN 1 ELSE 0 END) as open_count,
            SUM(CASE WHEN status='in_progress' THEN 1 ELSE 0 END) as in_progress_count,
            SUM(CASE WHEN status='escalated' THEN 1 ELSE 0 END) as escalated_count,
            SUM(CASE WHEN status='resolved' THEN 1 ELSE 0 END) as resolved_count,
            SUM(CASE WHEN status='closed' THEN 1 ELSE 0 END) as closed_count,
            SUM(CASE WHEN category='billing' THEN 1 ELSE 0 END) as billing_count,
            SUM(CASE WHEN category='technical' THEN 1 ELSE 0 END) as technical_count,
            SUM(CASE WHEN category='ops' THEN 1 ELSE 0 END) as ops_count,
            SUM(CASE WHEN category='unknown' THEN 1 ELSE 0 END) as unknown_count,
            SUM(CASE WHEN priority='critical' THEN 1 ELSE 0 END) as critical_count
        FROM tickets
    """
    with _get_conn() as conn:
        row = conn.execute(sql).fetchone()
    return _row_to_dict(row)
