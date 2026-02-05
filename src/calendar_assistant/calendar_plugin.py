from typing import Annotated, Optional
import logging
from semantic_kernel.functions import kernel_function
from calendar_assistant import db
from calendar_assistant.models import EventCreate, EventPatch, parse_iso_datetime_to_ts, format_ts_to_local
from calendar_assistant.config import CALENDAR_DB_PATH

logger = logging.getLogger(__name__)

class CalendarPlugin:
    @kernel_function(
        name="create_event",
        description="Creates a new calendar event with a title, start and end time."
    )
    def create_event(
        self,
        title: Annotated[str, "The title of the event"],
        start_iso: Annotated[str, "Start time in ISO format (e.g. 2026-02-05T10:00)"],
        end_iso: Annotated[str, "End time in ISO format (e.g. 2026-02-05T11:00)"],
        location: Annotated[Optional[str], "Optional location of the event"] = None,
        notes: Annotated[Optional[str], "Optional notes or description"] = None
    ) -> str:
        try:
            start_ts = parse_iso_datetime_to_ts(start_iso)
            end_ts = parse_iso_datetime_to_ts(end_iso)

            if end_ts <= start_ts:
                return "Error: End time must be after start time."

            event_create = EventCreate(
                title=title,
                start_ts=start_ts,
                end_ts=end_ts,
                location=location,
                notes=notes
            )
            event = db.create_event(CALENDAR_DB_PATH, event_create)
            return f"Event created successfully with ID: {event.id}. Title: {event.title} from {format_ts_to_local(event.start_ts)} to {format_ts_to_local(event.end_ts)}."
        except Exception as e:
            logger.error(f"Error creating event: {e}")
            return f"Error: {str(e)}"

    @kernel_function(
        name="list_events",
        description="Lists events within a specific time range."
    )
    def list_events(
        self,
        start_iso: Annotated[str, "Start of search range (ISO format)"],
        end_iso: Annotated[str, "End of search range (ISO format)"],
        query_text: Annotated[Optional[str], "Optional text to filter events by title or notes"] = None
    ) -> str:
        try:
            start_ts = parse_iso_datetime_to_ts(start_iso)
            end_ts = parse_iso_datetime_to_ts(end_iso)
            events = db.list_events(CALENDAR_DB_PATH, start_ts, end_ts, query_text)

            if not events:
                return "No events found in this range."

            res = []
            for e in events:
                res.append(f"- [{e.id[:8]}] {e.title}: {format_ts_to_local(e.start_ts)} to {format_ts_to_local(e.end_ts)} @ {e.location or 'N/A'}")
            return "\n".join(res)
        except Exception as e:
            return f"Error: {str(e)}"

    @kernel_function(
        name="get_event",
        description="Gets details of a specific event by its ID."
    )
    def get_event(
        self,
        event_id: Annotated[str, "The full ID of the event"]
    ) -> str:
        event = db.get_event(CALENDAR_DB_PATH, event_id)
        if not event:
            return "Event not found."
        return (f"Event ID: {event.id}\nTitle: {event.title}\nStart: {format_ts_to_local(event.start_ts)}\n"
                f"End: {format_ts_to_local(event.end_ts)}\nLocation: {event.location}\nNotes: {event.notes}")

    @kernel_function(
        name="update_event",
        description="Updates an existing event."
    )
    def update_event(
        self,
        event_id: Annotated[str, "The full ID of the event to update"],
        title: Annotated[Optional[str], "New title"] = None,
        start_iso: Annotated[Optional[str], "New start time (ISO format)"] = None,
        end_iso: Annotated[Optional[str], "New end time (ISO format)"] = None,
        location: Annotated[Optional[str], "New location"] = None,
        notes: Annotated[Optional[str], "New notes"] = None
    ) -> str:
        try:
            patch = EventPatch(
                title=title,
                start_ts=parse_iso_datetime_to_ts(start_iso) if start_iso else None,
                end_ts=parse_iso_datetime_to_ts(end_iso) if end_iso else None,
                location=location,
                notes=notes
            )
            updated = db.update_event(CALENDAR_DB_PATH, event_id, patch)
            if not updated:
                return "Event not found or update failed."
            return f"Event {event_id} updated successfully."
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
