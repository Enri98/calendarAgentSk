import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")
APP_TIMEZONE = os.getenv("APP_TIMEZONE", "Europe/Rome")
CALENDAR_DB_PATH = os.getenv("CALENDAR_DB_PATH", "calendar.db")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
