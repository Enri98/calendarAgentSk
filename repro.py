
import asyncio
from src.calendar_assistant.agent import CalendarAgent

async def main():
    agent = CalendarAgent()
    print("--- Start Test ---")

    # Turn 1
    print("\nTurn 1: Request creation")
    r1 = await agent.chat("Add an event for tomorrow called 'Corso Agenti AI' from 9am to 13")
    print(f"Agent: {r1}")

    # Turn 2: Provide date
    print("\nTurn 2: Provide date")
    r2 = await agent.chat("Tomorrow is 2026-02-06")
    print(f"Agent: {r2}")

    # Turn 3: Add another
    print("\nTurn 3: Add another")
    r3 = await agent.chat("Add another event for tomorrow, it's called 'Buddy meeting' at 2.30pm for 15 minutes")
    print(f"Agent: {r3}")

if __name__ == "__main__":
    asyncio.run(main())
