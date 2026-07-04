"""
mailgun_client.py — Thin wrapper around Mailgun's HTTP API.

This is the only file in the app that knows Mailgun's endpoints and
payload shapes. Everything else (storage, CLI) calls these two
functions and never touches `requests` or a Mailgun URL directly.
This is the core of the mental model: sending email is just an
HTTP call, not a mail server integration.
"""

import requests
from config import MAILGUN_API_KEY, MAILGUN_DOMAIN, MAILGUN_BASE_URL


def send_email(to, subject, body, sender):
    """
    Sends one transactional email through Mailgun's Messages API.

    Two details that trip people up the first time:
    1. Auth is HTTP Basic Auth with the literal username "api" —
       your API key is the password, not a bearer token.
    2. Mailgun expects form-encoded data (`data=`), not JSON
       (`json=`), even though the response comes back as JSON.
    """
    response = requests.post(
        f"{MAILGUN_BASE_URL}/{MAILGUN_DOMAIN}/messages",
        auth=("api", MAILGUN_API_KEY),
        data={
            "from": sender,
            "to": to,
            "subject": subject,
            "text": body,
        },
    )
    response.raise_for_status()  # Raises on 4xx/5xx instead of failing silently
    return response.json()  # Includes Mailgun's own message id, used to check status later


def get_delivery_status(message_id):
    """
    Looks up the delivery status of a previously sent email via
    Mailgun's Events API.

    Mailgun has no "get status by id" endpoint — you query the event
    log and filter by message id instead. Two things worth noting:

    - The id Mailgun returns from send_email() is wrapped in angle
      brackets (e.g. "<abc123@domain>"), but the Events filter expects
      the bare id, so it's stripped here.
    - The event log can lag a few seconds behind the send call, so a
      fresh message may briefly return no events at all.
    """
    clean_id = message_id.strip("<>")

    response = requests.get(
        f"{MAILGUN_BASE_URL}/{MAILGUN_DOMAIN}/events",
        auth=("api", MAILGUN_API_KEY),
        params={"message-id": clean_id},
    )
    response.raise_for_status()
    events = response.json().get("items", [])

    if not events:
        return "unknown"  # Nothing logged yet — try again shortly

    return events[0].get("event", "unknown")  # Most recent event is first
