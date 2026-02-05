# Mini Project: Local Calendar Assistant (Semantic Kernel + Gemini)

## Goal
Build a minimal “calendar assistant” that can:
1) add events to a local calendar, and
2) answer questions about existing events (agenda, search, details).
Input is plain text; output is either a confirmation of the action taken or an answer grounded in stored events.

## Hard Constraints
- Framework: Microsoft Semantic Kernel (Python) as the orchestration layer (Kernel + Plugins).
  Ref: Kernel is the main entry point for managing plugins and AI services.
  Ref: Plugins expose callable functions for the AI.
- LLM: Google Gemini API (cheap model tier preferred) with function calling/tool use.
  Ref: Gemini Function Calling docs.
- Runtime: Python 3.13 in VS Code; code written via GitHub Copilot.
- Data must remain local: calendar stored on disk (no external calendar providers).

## Local Calendar Storage (MVP)
- Use a single local SQLite file (e.g., `calendar.db`) for events.
- Provide a thin data-access layer (create/list/get/update/delete) used by the agent plugin functions.

## Agent Approach
- Use Semantic Kernel automatic function calling: the model selects and calls plugin functions as needed.
  Ref: SK planning guidance emphasizes function calling as the primary approach.

## Functions to Implement (Calendar Plugin)
Minimum set:
- create_event(title, start_dt, end_dt, location?, notes?, timezone?) -> event_id
- list_events(start_dt, end_dt, timezone?, query_text?) -> events[]
- get_event(event_id) -> event
- update_event(event_id, fields...) -> event
- delete_event(event_id) -> success

## Non-Goals (for MVP)
- Recurring events, invitations, sync with Google/Microsoft calendars, UI.
- Complex natural-language date parsing beyond basic cases (only add later if needed).

## Reliability Rules
- Never invent events. For any “what do I have…” question, always call list/search functions.
- If required fields for create/update are missing (title/start/end), ask a single targeted clarification.
