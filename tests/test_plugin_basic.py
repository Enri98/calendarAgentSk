import pytest
from calendar_assistant.calendar_plugin import CalendarPlugin

def test_plugin_create_invalid_range():
    plugin = CalendarPlugin()
    # Mocking DB is not strictly required here as it fails before DB call
    res = plugin.create_event(
        title="Bad Event",
        start_iso="2026-02-05T12:00",
        end_iso="2026-02-05T11:00" # End before start
    )
    assert "Error: End time must be after start time" in res

def test_plugin_invalid_iso():
    plugin = CalendarPlugin()
    res = plugin.create_event(
        title="Bad ISO",
        start_iso="invalid",
        end_iso="2026-02-05T11:00"
    )
    assert "Error:" in res
