import os
import pytest
from calendar_assistant import db
from calendar_assistant.models import EventCreate

DB_PATH = "test_calendar.db"

@pytest.fixture
def clean_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    db.init_db(DB_PATH)
    yield DB_PATH
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

def test_create_and_get_event(clean_db):
    event_in = EventCreate(
        title="Test Event",
        start_ts=1700000000,
        end_ts=1700003600,
        location="Milan",
        notes="Some notes"
    )
    created = db.create_event(clean_db, event_in)
    assert created.title == "Test Event"
    assert created.id is not None

    fetched = db.get_event(clean_db, created.id)
    assert fetched.id == created.id
    assert fetched.title == "Test Event"

def test_list_events(clean_db):
    db.create_event(clean_db, EventCreate(title="E1", start_ts=100, end_ts=200))
    db.create_event(clean_db, EventCreate(title="E2", start_ts=300, end_ts=400))

    events = db.list_events(clean_db, 0, 500)
    assert len(events) == 2

    events_filtered = db.list_events(clean_db, 0, 250)
    assert len(events_filtered) == 1
    assert events_filtered[0].title == "E1"
