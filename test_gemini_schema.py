
import asyncio
import os
from dotenv import load_dotenv
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.google.google_ai.services.google_ai_chat_completion import GoogleAIChatCompletion
from semantic_kernel.connectors.ai.google.google_ai.google_ai_prompt_execution_settings import GoogleAIChatPromptExecutionSettings
from src.calendar_assistant.calendar_plugin import CalendarPlugin
import semantic_kernel.schema.kernel_json_schema_builder as schema_builder

# Apply the patch for Gemini types
schema_builder.TYPE_MAPPING["string"] = "STRING"
schema_builder.TYPE_MAPPING["number"] = "NUMBER"
schema_builder.TYPE_MAPPING["integer"] = "INTEGER"
schema_builder.TYPE_MAPPING["boolean"] = "BOOLEAN"
schema_builder.TYPE_MAPPING["array"] = "ARRAY"
schema_builder.TYPE_MAPPING["object"] = "OBJECT"

async def test_agent():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    kernel = Kernel()

    chat_service = GoogleAIChatCompletion(
        gemini_model_id="gemini-2.0-flash-lite",
        api_key=api_key,
    )
    kernel.add_service(chat_service)
    kernel.add_plugin(CalendarPlugin(), "calendar")

    settings = GoogleAIChatPromptExecutionSettings(
        max_output_tokens=1024,
        temperature=0.7,
        tool_call_behavior="auto"
    )

    print("Agent initialized. Attempting to generate tool definitions...")

    try:
        # This usually triggers the validation in google-genai
        # semantic-kernel will try to convert the plugin functions to Gemini tools
        # during the first invocation.
        from semantic_kernel.functions.kernel_arguments import KernelArguments

        # We don't need to actually call the API, just see if it generates the request correctly
        # But calling it with a simple prompt is the best test.
        result = await kernel.invoke_prompt(
            "I am in Rome. Today is 2026-02-05. List my events for today.",
            settings=settings,
            arguments=KernelArguments()
        )
        print("Success!")
        print(result)
    except Exception as e:
        print(f"FAILED with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_agent())
