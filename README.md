# MyAssistant — Core Module

A Persian-friendly Python core for a personal task assistant. This repository snapshot contains the task-management domain logic, SQLite storage layer, database schema, and tests.

## Included
- Task title validation and recurrence validation
- Reminder schedule calculation
- Persian/Arabic digit and Persian-language clock normalization
- SQLite storage for categories, tasks, daily templates, daily checks, and reminders
- Automated tests for the core logic and database schema

## Project status
This is an early development snapshot. It contains the backend/core modules only; it does **not** yet include the Telegram bot interface, bot token configuration, deployment setup, or a complete runnable application entry point.

## Requirements
- Python 3.10+
- SQLite (included with most Python installations)

No third-party Python packages are required for the included core modules and tests.

## Run tests
From the repository root:

```bash
python -m unittest discover -s tests -v
python test_env.py
```

## Security
Do not commit Telegram bot tokens, API keys, passwords, personal data, or real user databases. Store secrets in environment variables and keep local `.env` files out of Git.
