import secrets
import re
import string
from urllib.parse import urlsplit

ALPHABET = string.ascii_letters + string.digits


def generate_short_code(length: int = 7) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def normalize_and_validate_url(value: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValueError("URL is required")
    parsed = urlsplit(normalized)
    if parsed.scheme.lower() not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS URLs are allowed")
    if not parsed.netloc:
        raise ValueError("Enter a valid URL")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed")
    return normalized


def validate_custom_alias(value: str | None) -> str | None:
    if value is None or value == "":
        return None
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", value):
        raise ValueError("Custom link name must be 1-32 letters, numbers, hyphens, or underscores")
    return value
