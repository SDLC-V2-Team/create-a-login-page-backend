"""Application configuration.

Reads settings from environment variables (see .env.example). PostgreSQL is the
mandated persistent store per ADR-002.
"""
import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration sourced from environment variables."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"

    # PostgreSQL connection string (ADR-002).
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql://login_user:login_pass@localhost:5432/login_db",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
