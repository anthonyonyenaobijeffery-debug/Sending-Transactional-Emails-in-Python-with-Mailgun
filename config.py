"""
config.py — Loads Mailgun credentials and app settings from the environment.

Keeping all configuration in one place means the rest of the app never
touches os.environ directly. This is the "clean architecture" boundary
for this stack: config/secrets are isolated from the API integration
logic and from the CLI.
"""

import os
from pathlib import Path


def _load_dotenv(path=".env"):
    """
    Minimal .env file loader — no extra dependencies required beyond
    the standard library.

    Reads KEY=VALUE lines from a .env file into os.environ. Real
    environment variables (e.g. set in a shell or CI) always take
    priority and are never overwritten.
    """
    env_path = Path(path)
    if not env_path.exists():
        return

    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()

MAILGUN_API_KEY = os.environ.get("MAILGUN_API_KEY")
MAILGUN_DOMAIN = os.environ.get("MAILGUN_DOMAIN")
MAILGUN_SENDER = os.environ.get("MAILGUN_SENDER")

# Mailgun has separate US and EU API hosts. Free/sandbox accounts use the US host by default.
MAILGUN_BASE_URL = os.environ.get("MAILGUN_BASE_URL", "https://api.mailgun.net/v3")


def validate_config():
    """Fail fast with a clear message if required credentials are missing."""
    required = {
        "MAILGUN_API_KEY": MAILGUN_API_KEY,
        "MAILGUN_DOMAIN": MAILGUN_DOMAIN,
        "MAILGUN_SENDER": MAILGUN_SENDER,
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        raise EnvironmentError(
            f"Missing required environment variable(s): {', '.join(missing)}. "
            f"Copy .env.example to .env and fill in your Mailgun credentials."
        )
