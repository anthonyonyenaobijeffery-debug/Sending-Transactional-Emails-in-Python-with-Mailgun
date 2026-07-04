"""
main.py — Command-line interface tying the app together.

This is the only file that talks to the user. It never calls
`requests` or touches the JSON file directly — it delegates to
mailgun_client.py and storage.py. That separation is the app's
architecture in a nutshell:

    main.py           -> user interaction (CLI menu)
    mailgun_client.py -> talks to Mailgun's API
    storage.py        -> local CRUD record-keeping
    config.py         -> credentials and settings
"""

from datetime import datetime, timezone

import config
import mailgun_client
import storage


def create_email():
    to = input("Recipient email: ").strip()
    subject = input("Subject: ").strip()
    body = input("Body text: ").strip()

    # This is the whole "send an email" step: one HTTP call, no mail server involved.
    result = mailgun_client.send_email(
        to=to,
        subject=subject,
        body=body,
        sender=config.MAILGUN_SENDER,
    )

    record = storage.create_record({
        "to": to,
        "subject": subject,
        "mailgun_message_id": result["id"],
        "status": "queued",  # Mailgun has accepted it — that's not the same as "delivered"
        "sent_at": datetime.now(timezone.utc).isoformat(),
    })

    print(f"\nSent. Local record #{record['id']} created. Mailgun says: {result['message']}\n")


def list_emails():
    records = storage.list_records()
    if not records:
        print("\nNo emails logged yet.\n")
        return

    print()
    for r in records:
        print(f"#{r['id']} | to: {r['to']} | subject: {r['subject']} | status: {r['status']}")
    print()


def refresh_status():
    record_id = input("Record id to refresh: ").strip()
    record = storage.get_record(record_id)
    if not record:
        print("\nNo record with that id.\n")
        return

    # This is the "confirm delivery" step: ask Mailgun what actually happened.
    status = mailgun_client.get_delivery_status(record["mailgun_message_id"])
    updated = storage.update_record_status(record_id, status)
    print(f"\nRecord #{updated['id']} status updated to: {updated['status']}\n")


def delete_email():
    record_id = input("Record id to delete: ").strip()
    deleted = storage.delete_record(record_id)
    print("\nDeleted.\n" if deleted else "\nNo record with that id.\n")


def main_menu():
    config.validate_config()

    actions = {
        "1": ("Send a new email (Create)", create_email),
        "2": ("List logged emails (Read)", list_emails),
        "3": ("Refresh delivery status (Update)", refresh_status),
        "4": ("Delete a logged email (Delete)", delete_email),
        "5": ("Quit", None),
    }

    while True:
        print("--- Mailgun Transactional Email Manager ---")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")

        choice = input("Choose an option: ").strip()
        if choice == "5":
            break

        action = actions.get(choice)
        if not action:
            print("\nInvalid choice.\n")
            continue

        try:
            action[1]()
        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    main_menu()
