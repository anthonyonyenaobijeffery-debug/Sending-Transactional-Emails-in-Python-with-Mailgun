"""
storage.py — Local CRUD persistence for email records.

Mailgun doesn't keep "your" list of sent emails — it only stores raw
delivery events. This module keeps a simple local record of what your
app sent, so you have something to list, inspect, update, and delete.

Records are stored in a single JSON file (sent_emails.json) so the
app has no dependencies beyond the standard library. Each record
looks like:

{
    "id": "1",
    "to": "someone@example.com",
    "subject": "Welcome!",
    "mailgun_message_id": "<...@sandbox...mailgun.org>",
    "status": "queued",
    "sent_at": "2026-07-05T10:00:00+00:00"
}
"""

import json
from pathlib import Path

STORAGE_FILE = Path("sent_emails.json")


def _read_all():
    if not STORAGE_FILE.exists():
        return []
    return json.loads(STORAGE_FILE.read_text())


def _write_all(records):
    STORAGE_FILE.write_text(json.dumps(records, indent=2))


def create_record(record):
    """CREATE — append a new email record after it's been sent."""
    records = _read_all()
    record["id"] = str(len(records) + 1)
    records.append(record)
    _write_all(records)
    return record


def list_records():
    """READ (all) — return every locally logged email record."""
    return _read_all()


def get_record(record_id):
    """READ (one) — return a single record by id, or None if not found."""
    return next((r for r in _read_all() if r["id"] == record_id), None)


def update_record_status(record_id, new_status):
    """UPDATE — sync a record's status field after checking Mailgun."""
    records = _read_all()
    for r in records:
        if r["id"] == record_id:
            r["status"] = new_status
            _write_all(records)
            return r
    return None


def delete_record(record_id):
    """DELETE — remove a record from the local log (Mailgun is untouched)."""
    records = _read_all()
    remaining = [r for r in records if r["id"] != record_id]
    if len(remaining) == len(records):
        return False
    _write_all(remaining)
    return True
