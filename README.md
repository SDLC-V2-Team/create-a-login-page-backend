# Login Service

Server-side rendered login application implementing **REQ-001: create a login page**.

## Architecture

This repository is the **Web Application (Flask)** service. It is a monolithic,
server-side rendered app (ADR-001) that:

- Serves the login form to the **browser client** via Jinja2 templates.
- Validates credentials against a **PostgreSQL** database (ADR-002).
- Stores passwords using **bcrypt** hashing (ADR-003).

| ADR | Decision |
| --- | --- |
| ADR-001 | Monolithic Flask + Jinja2 server-side rendering |
| ADR-002 | PostgreSQL for persistent user storage |
| ADR-003 | bcrypt password hashing |

## Tech Stack

- Python 3.12
- Flask 3 + Flask-SQLAlchemy + Flask-WTF
- PostgreSQL 16
- bcrypt
- gunicorn (production WSGI server)

## Project Layout

```
.
├── app/
│   ├── __init__.py        # application factory
│   ├── config.py          # env-driven configuration
│   ├── extensions.py      # shared SQLAlchemy instance
│   ├── models.py          # User model
│   ├── security.py        # bcrypt helpers
│   ├── forms.py           # WTForms login form
│   ├── routes.py          # login / dashboard / logout routes
│   ├── templates/         # Jinja2 templates (served to browser client)
│   └── static/css/        # stylesheet
├── db/init.sql            # PostgreSQL schema
├── scripts/seed.py        # create an initial user
├── tests/                 # pytest suite
├── Dockerfile
├── docker-compose.yml
└── run.py                 # entry point
```

## Quick Start (Docker)

```bash
docker compose up --build
```

The app is available at <http://localhost:5000/login>.

Seed a user inside the running web container:

```bash
docker compose exec web python -m scripts.seed alice s3cret
```

## Local Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # adjust DATABASE_URL / SECRET_KEY
python -m scripts.seed alice s3cret
python run.py
```

## Tests

```bash
pytest -q
```

Tests run against an in-memory SQLite database for speed; production uses
PostgreSQL as mandated by ADR-002.

## Security Notes

- Passwords are never stored in plaintext — only bcrypt hashes (ADR-003).
- CSRF protection is enabled via Flask-WTF.
- Login failures return a generic message to avoid user enumeration.
- Set a strong `SECRET_KEY` in production.
