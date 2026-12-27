import secrets
import string
from urllib.parse import urlparse

from database import get_url, create_url

ALPHABET = string.ascii_letters + string.digits
DEFAULT_CODE_LENGTH = 6


def validate_url(url):
    if not isinstance(url, str) or not url.strip():
        return False

    if any(char.isspace() for char in url):
        return False

    try:
        parsed = urlparse(url)

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )
    except ValueError:
        return False


def generate_short_code(length=DEFAULT_CODE_LENGTH):
    if length < 1:
        raise ValueError("Code length must be positive")

    return "".join(
        secrets.choice(ALPHABET)
        for _ in range(length)
    )


def generate_unique_code():
    while True:
        code = generate_short_code()

        if get_url(code) is None:
            return code


def shorten_url(original_url):
    if not validate_url(original_url):
        raise ValueError("Invalid URL")

    short_code = generate_unique_code()

    return create_url(original_url, short_code)