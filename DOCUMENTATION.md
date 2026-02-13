# Local Calendar Assistant - Documentation

## 1. Project Overview
The **Local Calendar Assistant** is a command-line application that allows users to manage their personal calendar using natural language. It leverages **Google Gemini** for language processing and **Microsoft Semantic Kernel** as the orchestration framework. All data is stored locally in a SQLite database to ensure privacy and offline availability.

## 2. System Workflow
The assistant follows a deterministic workflow to process user requests:

1.  **User Input**: The user provides a natural language prompt via the CLI (e.g., "Add a meeting tomorrow at 3 PM").
2.  **Orchestration (Semantic Kernel)**: The `CalendarAgent` receives the input and sends it to the configured LLM (Gemini) along with the available tool definitions (functions from `CalendarPlugin`).
3.  **Tool Selection**: Gemini analyzes the user's intent. If the intent matches a calendar operation, it generates a "Tool Call" with the necessary parameters (e.g., title, start time, end time).
4.  **Function Execution**: Semantic Kernel automatically executes the corresponding method in `CalendarPlugin`.
5.  **Data Persistence (Database)**: The plugin method calls the `db` module, which performs SQL operations on the `calendar.db` file.
6.  **Response Generation**: The result of the operation is returned to the agent, which then generates a concise natural language confirmation for the user.

---

## 3. Module Breakdown

### `src/calendar_assistant/`

#### [agent.py](src/calendar_assistant/agent.py)
The core orchestration module.
- **`CalendarAgent` Class**: Initializes the Semantic Kernel, registers the Gemini AI service, and adds the `CalendarPlugin`.
- **`chat(user_input)`**: The main entry point for processing messages. It manages the `ChatHistory`, configures `FunctionChoiceBehavior` for automatic tool calling, and cleans up history to prevent token overflow.
- **History Management**: Includes logic to remove internal tool call messages that Gemini might find redundant in subsequent turns, ensuring a clean context.

#### [calendar_plugin.py](src/calendar_assistant/calendar_plugin.py)
The bridge between the LLM and the local database.
- Uses the `@kernel_function` decorator to expose Python methods to the AI.
- **Functions**:
    - `create_event`: Converts ISO strings to timestamps and stores new events.
    - `list_events`: Queries events within a specific time range.
    - `get_event`: Retrieves details for a specific event ID.
    - `update_event`: Applies partial updates (Patch) to existing events.
    - `delete_event` / `delete_multiple_events`: Removes one or more events.
    - `get_current_time`: Essential for the LLM to understand "today" or "tomorrow" relative to the current moment.
- **Aliases**: Provides duplicate functions with a `calendar_` prefix (e.g., `calendar_create_event`) to handle cases where the model might hallucinate prefixes based on plugin naming.

#### [db.py](src/calendar_assistant/db.py)
The Low-level Data Access Layer.
- Manages the SQLite connection and schema.
- **`init_db`**: Creates the `events` table with indexes on `start_ts` and `end_ts` for performant range queries.
- **CRUD Operations**: Contains specific functions (`create_event`, `list_events`, `get_event`, `update_event`, `delete_event`) that execute raw SQL and return Pydantic models.

#### [models.py](src/calendar_assistant/models.py)
Data structures and utilities.
- Defines **Pydantic** models (`Event`, `EventCreate`, `EventPatch`) for strict validation of calendar data.
- **`parse_iso_datetime_to_ts`**: Centralized logic for converting ISO 8601 strings (from Gemini) into Unix timestamps, applying the default project timezone (`Europe/Rome`).
- **`format_ts_to_local`**: Converts timestamps back into human-readable strings for display.

#### [cli.py](src/calendar_assistant/cli.py)
The User Interface.
- Implements a standard REPL (Read-Eval-Print Loop).
- Handles commands like `/exit`, `/help`, and `/reset`.

#### [config.py](src/calendar_assistant/config.py)
Environment management.
- **`config.py`**: Loads variables from the `.env` file using `python-dotenv`. Provides defaults for constants like `APP_TIMEZONE` and `GEMINI_MODEL`.

- **`logging_utils.py`**: Configures a unified logger for the application, reducing noise from external libraries like `semantic_kernel`.

---

## 4. Technical Nuances & Compatibility

### Gemini Type Mapping Patch
In [agent.py](src/calendar_assistant/agent.py), we manually patch the `TYPE_MAPPING` in `semantic_kernel`. This is necessary because the Gemini API expects JSON schema types in uppercase (e.g., `STRING` instead of `string`), and standard Semantic Kernel types sometimes cause validation errors with Google's GenAI SDK.

### History Pruning
To maintain performance and stay within context limits, the `CalendarAgent` automatically prunes tool-call messages and keeps only the last 10-12 conversation turns. It preserves the system instructions at the beginning of the history.

## 5. Development and Testing

The project includes several test scripts to verify individual components:
- **[tests/test_db_basic.py](tests/test_db_basic.py)**: Validates SQLite CRUD operations using `pytest`.
- **[test_agent_direct.py](test_agent_direct.py)**: A script to test the full agent loop without the CLI.
- **[test_gemini_schema.py](test_gemini_schema.py)**: Specifically tests that the JSON schema generated for the tools is compatible with the Gemini API.

---

## 6. Why This Architecture?

- **Semantic Kernel**: We used SK because it provides a standardized way to plug in different LLMs and native functions. It abstracts the complexity of formatting tool-call requests.
- **Gemini 2.0 Flash Lite**: Chosen for its high speed, low cost, and strong performance in function-calling tasks. It excels at extracting structured data from messy user input.
- **Local SQLite**: Keeps the project lightweight and "zero-config" for the database. SQLite is perfect for a personal single-user assistant.
- **Pydantic Models**: Ensures that the data passed between the LLM, the Plugin, and the DB is always valid and consistent.
