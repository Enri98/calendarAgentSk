# Local Calendar Assistant

A minimal agent that manages a local SQLite calendar using **Microsoft Semantic Kernel** and **Google Gemini**.

## Features
- Natural language interface to manage your calendar.
- Local SQLite storage (`calendar.db`).
- Europe/Rome timezone support.
- Function calling for deterministic calendar operations.
- Lightweight and fast (Gemini Flash).

## Setup

1.  **Python 3.13** is required.
2.  Create and activate a virtual environment:
    ```bash
    py -3.13 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    ```
3.  Install dependencies:
    ```bash
    pip install -e .
    ```
4.  Configure `.env`:
    ```bash
    cp .env.example .env
    ```
    Edit `.env` and add your `GEMINI_API_KEY`.

## Usage

Run the CLI:
```bash
python -m calendar_assistant.cli
```

### Example Commands
- "Add a meeting with the team tomorrow at 9:00 for 45 minutes."
- "What's on my agenda today?"
- "Remove my meeting at 10:00."
- "Change the location of my dinner to 'Grand Hotel'."

## Tests
Run tests with pytest:
```bash
pytest
```
