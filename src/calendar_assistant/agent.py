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
            "You have access to tools: create_event, list_events, get_event, update_event, delete_event, delete_multiple_events, get_current_time. "
            "Use 'get_current_time' to check the current date/time. "
            "When creating or listing events, YOU MUST CALCULATE the ISO 8601 start/end strings yourself from the user's natural language request. "
            "DO NOT ask the user for ISO dates. "
            "For multiple deletions, list them first to get their IDs, then use 'delete_multiple_events' with the comma-separated IDs. "
            "Never invent events. Ask ONE clarification if needed. "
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

                # Sanitize history: remove Tool messages and ToolCall assistant messages
                # This works around Gemini connector strictness on history structure
                new_msgs = []
                for msg in self.history:
                    if msg.role == AuthorRole.TOOL:
                        continue
                    if msg.role == AuthorRole.ASSISTANT:
                        # Keep only if it has text content
                        if msg.content and len(msg.content.strip()) > 0:
                            new_msgs.append(msg)
                        continue
                    new_msgs.append(msg)
                self.history.messages = new_msgs

                # Keep history from growing too large (max 12 messages)
                # We remove from the middle to keep System (index 0) and local context
                if len(self.history) > 12:
                    # Remove oldest pair of User/Assistant (or ToolCall/ToolResult)
                    # We remove indices 1 and 2 until size is okay
                    while len(self.history) > 10:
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
