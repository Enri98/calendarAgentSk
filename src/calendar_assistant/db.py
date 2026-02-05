import sqlite3
import uuid
import time
from typing import List, Optional
from calendar_assistant.models import Event, EventCreate, EventPatch

def get_connection(db_path: str):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path: str):
    conn = get_connection(db_path)
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                start_ts INTEGER NOT NULL,
                end_ts INTEGER NOT NULL,
                timezone TEXT NOT NULL,
                location TEXT,
                notes TEXT,
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_events_start ON events(start_ts)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_events_end ON events(end_ts)")
        conn.commit()
    finally:
        conn.close()

def create_event(db_path: str, event_data: EventCreate) -> Event:
    now = int(time.time())
    event_id = str(uuid.uuid4())
    event = Event(
        id=event_id,
        created_at=now,
        updated_at=now,
        **event_data.model_dump()
    )
    conn = get_connection(db_path)
    try:
        conn.execute("""
            INSERT INTO events (id, title, start_ts, end_ts, timezone, location, notes, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event.id, event.title, event.start_ts, event.end_ts,
            event.timezone, event.location, event.notes,
            event.created_at, event.updated_at
        ))
        conn.commit()
    finally:
        conn.close()
    return event

def get_event(db_path: str, event_id: str) -> Optional[Event]:
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        if row:
            return Event(**dict(row))
    finally:
        conn.close()
    return None

def list_events(db_path: str, start_ts: int, end_ts: int, query_text: Optional[str] = None, limit: int = 50) -> List[Event]:
    query = "SELECT * FROM events WHERE end_ts >= ? AND start_ts <= ?"
    params = [start_ts, end_ts]

    if query_text:
        query += " AND (title LIKE ? OR notes LIKE ?)"
        params.extend([f"%{query_text}%", f"%{query_text}%"])

    query += " ORDER BY start_ts ASC LIMIT ?"
    params.append(limit)

    conn = get_connection(db_path)
    try:
        rows = conn.execute(query, params).fetchall()
        return [Event(**dict(row)) for row in rows]
    finally:
        conn.close()

def update_event(db_path: str, event_id: str, patch: EventPatch) -> Optional[Event]:
    existing = get_event(db_path, event_id)
    if not existing:
        return None

    data = patch.model_dump(exclude_unset=True)
    if not data:
        return existing

    data["updated_at"] = int(time.time())

    fields = ", ".join([f"{k} = ?" for k in data.keys()])
    params = list(data.values())
    params.append(event_id)

    conn = get_connection(db_path)
    try:
        conn.execute(f"UPDATE events SET {fields} WHERE id = ?", params)
        conn.commit()
    finally:
        conn.close()

    return get_event(db_path, event_id)

def delete_event(db_path: str, event_id: str) -> bool:
    conn = get_connection(db_path)
    try:
        cursor = conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()

def find_conflicts(db_path: str, start_ts: int, end_ts: int) -> List[Event]:
    # Overlap condition: start1 < end2 AND end1 > start2
    conn = get_connection(db_path)
    try:
        rows = conn.execute("""
            SELECT * FROM events
            WHERE start_ts < ? AND end_ts > ?
        """, (end_ts, start_ts)).fetchall()
        return [Event(**dict(row)) for row in rows]
    finally:
        conn.close()
