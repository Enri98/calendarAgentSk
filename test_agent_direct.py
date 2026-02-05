
import asyncio
from src.calendar_assistant.agent import CalendarAgent

async def main():
    agent = CalendarAgent()
    print("Testing 'Create an event'...")
    # Providing date since it asked before
    response = await agent.chat("I'm in Rome. Today is 2026-02-06. Add an event 'Coffee with Bob' today at 5pm for 30 minutes.")
    print(f"Response 1: {response}")

    response2 = await agent.chat("Add another event called 'Dinner with Alice' at 8pm today for 1 hour.")
    print(f"Response 2: {response2}")

if __name__ == "__main__":
    asyncio.run(main())
