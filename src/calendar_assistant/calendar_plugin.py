from typing import Annotated
import logging
from semantic_kernel.functions import kernel_function
from src.calendar_assistant import db
from src.calendar_assistant.models import EventCreate, EventPatch, parse_iso_datetime_to_ts, format_ts_to_local
from src.calendar_assistant.config import CALENDAR_DB_PATH

logger = logging.getLogger(__name__)

class CalendarPlugin:
    @kernel_function(
        name="create_event",
        description="Creates a new calendar event."
    )
    def create_event(
        self,
        title: Annotated[str, "The title of the event"],
        start_iso: Annotated[str, "Start time (ISO format)"],
        end_iso: Annotated[str, "End time (ISO format)"],
        location: Annotated[str, "Location"] = "",
        notes: Annotated[str, "Notes"] = ""
    ) -> str:
        try:
            start_ts = parse_iso_datetime_to_ts(start_iso)
            end_ts = parse_iso_datetime_to_ts(end_iso)
            event_create = EventCreate(
                title=title,
                start_ts=start_ts,
                end_ts=end_ts,
                location=location if location else None,
                notes=notes if notes else None
            )
            event = db.create_event(CALENDAR_DB_PATH, event_create)
            return f"Event created: ID {event.id}"
        except Exception as e:
            return f"Error: {str(e)}"

    @kernel_function(
        name="list_events",
        description="Lists events in a range."
    )
    def list_events(
        self,
        start_iso: Annotated[str, "Start ISO"],
        end_iso: Annotated[str, "End ISO"],
        query_text: Annotated[str, "Optional filter query"] = ""
    ) -> str:
        try:
            start_ts = parse_iso_datetime_to_ts(start_iso)
            end_ts = parse_iso_datetime_to_ts(end_iso)
            events = db.list_events(CALENDAR_DB_PATH, start_ts, end_ts, query_text if query_text else None)
            if not events: return "No events."
            return "\n".join([f"- [{e.id[:8]}] {e.title}: {format_ts_to_local(e.start_ts)}" for e in events])
        except Exception as e:
            return f"Error: {str(e)}"

    @kernel_function(
        name="get_event",
        description="Gets event details."
    )
    def get_event(
        self,
        event_id: Annotated[str, "The event ID"]
    ) -> str:
        event = db.get_event(CALENDAR_DB_PATH, event_id)
        if not event: return "Not found."
        return f"Event: {event.title} at {format_ts_to_local(event.start_ts)}"

    @kernel_function(
        name="update_event",
        description="Updates an event."
    )
    def update_event(
        self,
        event_id: Annotated[str, "The event ID"],
        title: Annotated[str, "New title"] = "",
        start_iso: Annotated[str, "New start ISO"] = "",
        end_iso: Annotated[str, "New end ISO"] = "",
        location: Annotated[str, "New location"] = "",
        notes: Annotated[str, "New notes"] = ""
    ) -> str:
        try:
            patch = EventPatch(
                title=title if title else None,
                start_ts=parse_iso_datetime_to_ts(start_iso) if start_iso else None,
                end_ts=parse_iso_datetime_to_ts(end_iso) if end_iso else None,
                location=location if location else None,
                notes=notes if notes else None
            )
            updated = db.update_event(CALENDAR_DB_PATH, event_id, patch)
            return "Updated." if updated else "Failed."
        except Exception as e:
            return f"Error: {str(e)}"

    @kernel_function(
        name="delete_event",
        description="Deletes an event."
    )
    def delete_event(
        self,
        event_id: Annotated[str, "The event ID"]
    ) -> str:
        success = db.delete_event(CALENDAR_DB_PATH, event_id)
        return "Deleted." if success else "Failed."

    @kernel_function(
        name="delete_event",
        description="Deletes an event from the calendar."
    )
    def delete_event(
        self,
        event_id: Annotated[str, "The full ID of the event to delete"]
    ) -> str:
        success = db.delete_event(CALENDAR_DB_PATH, event_id)
        return "Event deleted." if success else "Event not found."
