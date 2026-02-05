import logging
from calendar_assistant.config import LOG_LEVEL

def setup_logging():
    logging.basicConfig(
        level=LOG_LEVEL,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    # Reduce noise from semantic-kernel or other heavy libs if needed
    logging.getLogger("semantic_kernel").setLevel(logging.WARNING)
