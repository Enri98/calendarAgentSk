
import asyncio
from src.calendar_assistant.agent import CalendarAgent
from src.calendar_assistant import db
from src.calendar_assistant.config import CALENDAR_DB_PATH
from src.calendar_assistant.models import EventCreate

async def main():
    agent = CalendarAgent()
    print("--- Start Multi-Delete Test ---")
    
    # 1. Manually add events
    db.init_db(CALENDAR_DB_PATH)
    db.create_event(CALENDAR_DB_PATH, EventCreate(
        title="Event A", start_ts=1800000000, end_ts=1800003600))
    db.create_event(CALENDAR_DB_PATH, EventCreate(
        title="Event B", start_ts=1800005000, end_ts=1800008600))
    
    # 2. Ask agent to list them first (implicit context building)
    print("\nTurn 1: Check date")
    r1 = await agent.chat("What applies today?")
    print(f"Agent: {r1}")

    print("\nTurn 2: List future events")
    # Date 1800000000 is Approx Jan 2027
    r2 = await agent.chat("List events for the whole month of January 2027")
    print(f"Agent: {r2}")
    
    # 3. Ask to delete "all"
    print("\nTurn 3: Delete all")
    r3 = await agent.chat("Delete all events in January 2027")
    print(f"Agent: {r3}")

if __name__ == "__main__":
    asyncio.run(main())
