# reviewbot-demo-app

A tiny synthetic Flask + SQLite orders API. It is the target codebase used to demo and
evaluate a pull-request review bot. Nothing here is a real product, and no real data or
secrets are used. Some pull requests in this repository contain deliberate defects.

## Run the tests

    python -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt
    python -m pytest
    ruff check .

## Configuration (environment variables)

| Variable | Purpose |
|---|---|
| `DEMO_SECRET_KEY` | Required. Flask secret key. |
| `DEMO_DB` | SQLite file path (default `demo.sqlite3`). |
| `DEMO_EXPORT_DIR` | Where CSV exports are written (default `exports`). |
