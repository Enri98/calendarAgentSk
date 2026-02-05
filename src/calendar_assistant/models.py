from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
import zoneinfo
from calendar_assistant.config import APP_TIMEZONE

TZ_ROME = zoneinfo.ZoneInfo(APP_TIMEZONE)

class EventBase(BaseModel):
    title: str
    start_ts: int
    end_ts: int
    timezone: str = APP_TIMEZONE
    location: Optional[str] = None
    notes: Optional[str] = None

class EventCreate(EventBase):
    pass

class EventPatch(BaseModel):
    title: Optional[str] = None
    start_ts: Optional[int] = None
    end_ts: Optional[int] = None
    timezone: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None

class Event(EventBase):
    id: str
    created_at: int
    updated_at: int

def parse_iso_datetime_to_ts(iso_str: str) -> int:
    """Parses ISO string to unix timestamp. Assumes Rome if no TZ provided."""
    try:
        dt = datetime.fromisoformat(iso_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=TZ_ROME)
        return int(dt.timestamp())
    except ValueError as e:
        raise ValueError(f"Invalid ISO datetime format: {iso_str}") from e

def format_ts_to_local(ts: int) -> str:
    """Formats unix timestamp to local YYYY-MM-DD HH:MM string."""
    dt = datetime.fromtimestamp(ts, tz=TZ_ROME)
    return dt.strftime("%Y-%m-%d %H:%M")
