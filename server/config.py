import os
from dotenv import load_dotenv


def get_secret_key() -> str:
    """
    Single source of truth for JWT signing/verifying key.
    In production set SECRET_KEY in environment (.env).
    """
    # override=True so a stale process-level SECRET_KEY doesn't shadow the .env value
    load_dotenv(override=True)
    return os.getenv("SECRET_KEY") or "dev-secret-key-change-me-32-bytes-minimum!!"

