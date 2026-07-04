# Mailgun Transactional Email Manager

A minimal Python CLI for sending transactional emails through the Mailgun API and tracking their delivery status.

## What it does

A small CRUD app built around one idea: you don't need a mail server to send email from an app — you call an API.

| Operation | What it does |
|---|---|
| **Create** | Send a new transactional email via Mailgun's Messages API |
| **Read**   | List locally logged emails, or look one up by id |
| **Update** | Query Mailgun's Events API and sync a record's delivery status |
| **Delete** | Remove a record from the local log |

## Architecture

- `config.py` — loads Mailgun credentials from environment variables
- `mailgun_client.py` — the only file that calls Mailgun's API (via `requests`)
- `storage.py` — local JSON-file CRUD for email records
- `main.py` — CLI menu that wires the above together

## Prerequisites

- Basic Python knowledge
- Python 3.8+ installed
- A [Mailgun account](https://www.mailgun.com) (free tier is enough)
- `requests` installed: `pip install requests`

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and fill in your Mailgun credentials:
   ```bash
   cp .env.example .env
   ```
   Find `MAILGUN_API_KEY` and `MAILGUN_DOMAIN` under **Sending → Domain settings** in your Mailgun dashboard.
3. If you're using a free sandbox domain, add your test recipient's email under **Authorized Recipients** in the Mailgun dashboard first — sandbox domains only deliver to verified addresses.
4. Run the app:
   ```bash
   python main.py
   ```

## Notes

- Records are stored locally in `sent_emails.json`, created automatically on first send.
- Delivery status may briefly show `unknown` right after sending — Mailgun's event log takes a few seconds to catch up. Choose "Refresh delivery status" again after a moment.
