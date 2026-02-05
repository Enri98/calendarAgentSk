import asyncio
import sys
from calendar_assistant.agent import CalendarAgent
from calendar_assistant.db import init_db
from calendar_assistant import config, logging_utils

async def main():
    logging_utils.setup_logging()

    # Init DB
    init_db(config.CALENDAR_DB_PATH)

    agent = CalendarAgent()

    print("=== Local Calendar Assistant (Gemini + Semantic Kernel) ===")
    print(f"Timezone: {config.APP_TIMEZONE}")
    print("Commands: /help, /exit, /reset")
    print("-----------------------------------------------------------")

    while True:
        try:
            user_input = input("You > ").strip()

            if not user_input:
                continue

            if user_input == "/exit":
                print("Goodbye!")
                break
            elif user_input == "/help":
                print("Ask me to create events, list your agenda, or delete events.")
                print("Example: 'Create a meeting with Bob tomorrow at 10am for 1 hour'")
                continue
            elif user_input == "/reset":
                agent.reset()
                print("Conversation state cleared.")
                continue

            # Run agent chat
            response = await agent.chat(user_input)
            print(f"Agent > {response}")

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    if config.GEMINI_API_KEY == "your_key_here" or not config.GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY not set in .env file.")
        sys.exit(1)
    asyncio.run(main())
