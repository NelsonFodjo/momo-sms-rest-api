import base64
import hmac
import os


API_USER = os.getenv("API_USER", "admin")
API_PASS = os.getenv("API_PASS", "secret123")


def is_authorized(auth_header: str) -> bool:
    """Validates HTTP Basic Auth header using constant-time comparison."""
    if not auth_header or not auth_header.startswith("Basic "):
        return False
    try:
        encoded = auth_header.split(" ", 1)[1].strip()
        decoded = base64.b64decode(encoded).decode("utf-8")
        username, password = decoded.split(":", 1)
        return hmac.compare_digest(username, API_USER) and hmac.compare_digest(password, API_PASS)
    except Exception:
        return False
