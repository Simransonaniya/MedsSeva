import re

from app.core.config import settings


def sanitize_text(text: str) -> str:
    """Strip control characters and excess whitespace from user input."""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def validate_message_length(text: str) -> bool:
    return 0 < len(text) <= settings.MAX_MESSAGE_LENGTH
