"""Application configuration.

Values are loaded from a local `.env` file (see `.env.example`) so that
database credentials and the Flask secret key never live in source code.
"""

import os

from dotenv import load_dotenv

# The project root contains the .env file.
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
load_dotenv(os.path.join(BASE_DIR, ".env"))


def _int_env(name: str, default: int) -> int:
    """Read an integer environment variable without crashing on typos."""
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


class Config:
    """Default configuration used by the Flask application."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret-change-me")

    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = _int_env("DB_PORT", 3306)
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "crm_db")

    # Number of customer rows shown per page.
    CUSTOMERS_PER_PAGE = 8

    DEBUG = os.getenv("FLASK_DEBUG", "0").strip() == "1"
