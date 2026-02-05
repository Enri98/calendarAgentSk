import logging
import time
import asyncio
from typing import List, Dict, Tuple
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.google.google_ai import GoogleAIChatCompletion, GoogleAIChatPromptExecutionSettings
from semantic_kernel.contents import ChatHistory, AuthorRole
from semantic_kernel.connectors.ai.function_choice_behavior import FunctionChoiceBehavior
from semantic_kernel.schema.kernel_json_schema_builder import TYPE_MAPPING

# Fix for Gemini connector which expects uppercase types and no Unions in schemas
TYPE_MAPPING.update({
    str: "STRING",
    int: "INTEGER",
    float: "NUMBER",
    bool: "BOOLEAN",
    dict: "OBJECT",
    list: "ARRAY",
    "str": "STRING",
    "int": "INTEGER",
    "float": "NUMBER",
    "bool": "BOOLEAN",
    "dict": "OBJECT",
    "list": "ARRAY",
    "string": "STRING",
    "integer": "INTEGER",
    "number": "NUMBER",
    "boolean": "BOOLEAN",
    "object": "OBJECT",
    "array": "ARRAY",
})

from src.calendar_assistant.config import GEMINI_API_KEY, GEMINI_MODEL, APP_TIMEZONE
from src.calendar_assistant.calendar_plugin import CalendarPlugin

logger = logging.getLogger(__name__)

class CalendarAgent:
    def __init__(self):
        self.kernel = Kernel()

        # Add Gemini service
        self.service_id = "gemini"
        self.kernel.add_service(
            GoogleAIChatCompletion(
                service_id=self.service_id,
                gemini_model_id=GEMINI_MODEL,
                api_key=GEMINI_API_KEY
            )
        )

        # Register Plugin
        self.kernel.add_plugin(CalendarPlugin(), "calendar")

        # Conversation History (limited)
        self.system_message = (
            f"You are a calendar assistant for the {APP_TIMEZONE} timezone. "
            "You MUST use the calendar tools to manage events. "
            "Never invent events. If a request is ambiguous, ask ONE clarifying question. "
            "Be concise. Respond in plain text."
        )
        self.history = ChatHistory()
        self.history.add_system_message(self.system_message)

        # Cache for responses
        self.response_cache: Dict[str, Tuple[float, str]] = {}
        # Cache for common list queries (e.g. 'what is on my agenda today')
        self.list_cache: Dict[str, Tuple[float, str]] = {}

    async def chat(self, user_input: str) -> str:
        # Check simple response cache
        normalized_input = user_input.strip().lower()
        if normalized_input in self.response_cache:
            cache_ts, cached_res = self.response_cache[normalized_input]
            # Cache for 5 minutes for general chat
            if time.time() - cache_ts < 300:
                return cached_res

        self.history.add_user_message(user_input)

        # Configure execution settings for function calling
        settings: GoogleAIChatPromptExecutionSettings = self.kernel.get_prompt_execution_settings_from_service_id(self.service_id)
        settings.max_output_tokens = 512
        settings.temperature = 0.1
        settings.function_choice_behavior = FunctionChoiceBehavior.Auto()

        try:
            chat_service = self.kernel.get_service(self.service_id)

            result = await chat_service.get_chat_message_contents(
                chat_history=self.history,
                settings=settings,
                kernel=self.kernel
            )

            if result:
                response_text = str(result[0])

                # Update cache
                self.response_cache[normalized_input] = (time.time(), response_text)

                # Clean history for Gemini: remove tool calls/results to avoid naming conflicts on subsequent turns
                # We keep the User message and the final Assistant text response.
                new_messages = []
                for msg in self.history:
                    # Keep System, User, and Assistant (if it has text content)
                    if msg.role == AuthorRole.SYSTEM or msg.role == AuthorRole.USER:
                        new_messages.append(msg)
                    elif msg.role == AuthorRole.ASSISTANT and msg.content:
                        # Only keep assistant messages that have actual text
                        # (this excludes the intermediate messages that only contained tool calls)
                        new_messages.append(msg)

                self.history = ChatHistory()
                for m in new_messages:
                    self.history.add_message(m)

                # Keep history from growing too large
                if len(self.history) > 8:
                    # Keep system, remove oldest pair
                    self.history.messages.pop(1)
                    self.history.messages.pop(1)

                return response_text

            return "I couldn't process that request."

        except Exception as e:
            logger.error(f"Error in agent chat: {e}", exc_info=True)
            return f"Error: I encountered an issue while talking to the AI. {str(e)}"

    def reset(self):
        self.history = ChatHistory()
        self.history.add_system_message(self.system_message)
        self.response_cache.clear()
        self.list_cache.clear()

async def main():
    agent = CalendarAgent()
    print("--- Local Calendar Assistant (Gemini) ---")
    print("Type 'exit' to quit, 'reset' to clear history.")

    while True:
        try:
            user_input = input("\nYou: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit"):
                break
            if user_input.lower() == "reset":
                agent.reset()
                print("Conversation reset.")
                continue

            response = await agent.chat(user_input)
            print(f"Assistant: {response}")
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.ERROR)
    asyncio.run(main())
