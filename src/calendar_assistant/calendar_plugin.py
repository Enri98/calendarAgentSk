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
            if not events: return "No events found."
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
        description="Deletes an event from the calendar."
    )
    def delete_event(
        self,
        event_id: Annotated[str, "The full ID of the event to delete"]
    ) -> str:
        success = db.delete_event(CALENDAR_DB_PATH, event_id)
        return "Event deleted." if success else "Event not found."

    @kernel_function(
        name="delete_multiple_events",
        description="Deletes multiple events from the calendar."
    )
    def delete_multiple_events(
        self,
        event_ids: Annotated[str, "Comma-separated list of event IDs to delete"]
    ) -> str:
        ids = [eid.strip() for eid in event_ids.split(",") if eid.strip()]
        count = 0
        for eid in ids:
            if db.delete_event(CALENDAR_DB_PATH, eid):
                count += 1
        return f"Deleted {count} events."

    @kernel_function(
        name="get_current_time",
        description="Gets the current date and time."
    )
    def get_current_time(self) -> str:
        from datetime import datetime
        from src.calendar_assistant.models import TZ_ROME
        return datetime.now(TZ_ROME).isoformat()

    # --- Aliases to handle model hallucination of 'calendar_' prefix ---

    @kernel_function(
        name="calendar_list_events",
        description="Alias for list_events"
    )
    def calendar_list_events(
        self,
        start_iso: Annotated[str, "Start ISO"],
        end_iso: Annotated[str, "End ISO"],
        query_text: Annotated[str, "Optional filter query"] = ""
    ) -> str:
        return self.list_events(start_iso, end_iso, query_text)

    @kernel_function(
        name="calendar_delete_multiple_events",
        description="Alias for delete_multiple_events"
    )
    def calendar_delete_multiple_events(
        self,
        event_ids: Annotated[str, "Comma-separated list of event IDs to delete"]
    ) -> str:
        return self.delete_multiple_events(event_ids)

    @kernel_function(
        name="calendar_get_current_time",
        description="Alias for get_current_time"
    )
    def calendar_get_current_time(self) -> str:
        return self.get_current_time()

    @kernel_function(
        name="calendar_create_event",
        description="Alias for create_event"
    )
    def calendar_create_event(
        self,
        title: Annotated[str, "The title of the event"],
        start_iso: Annotated[str, "Start time (ISO format)"],
        end_iso: Annotated[str, "End time (ISO format)"],
        location: Annotated[str, "Location"] = "",
        notes: Annotated[str, "Notes"] = ""
    ) -> str:
        return self.create_event(title, start_iso, end_iso, location, notes)
    
    @kernel_function(
        name="calendar_delete_event",
        description="Alias for delete_event"
    )
    def calendar_delete_event(
        self,
        event_id: Annotated[str, "The full ID of the event to delete"]
    ) -> str:
        return self.delete_event(event_id)
