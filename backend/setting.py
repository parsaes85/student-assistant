"""Load application settings from environment variables and the project .env."""

import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    """Application configuration."""

    app_name: str
    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_name: str
    database_url: str


def _load_settings() -> Settings:
    """Read and validate settings from the process environment."""
    raw_db_port = os.getenv("DB_PORT", "5432")
    try:
        db_port = int(raw_db_port)
    except ValueError as error:
        raise ValueError("DB_PORT must be an integer.") from error

    if not 1 <= db_port <= 65535:
        raise ValueError("DB_PORT must be between 1 and 65535.")

    db_host = os.getenv("DB_HOST", "localhost")
    db_user = os.getenv("DB_USER", "notes")
    db_password = os.getenv("DB_PASSWORD", "notes")
    db_name = os.getenv("DB_NAME", "notes")

    database_url = os.getenv("DATABASE_URL") or (
        f"postgresql+asyncpg://{db_user}:{db_password}"
        f"@{db_host}:{db_port}/{db_name}"
    )

    return Settings(
        app_name=os.getenv("APP_NAME", "Student Assistant"),
        db_host=db_host,
        db_port=db_port,
        db_user=db_user,
        db_password=db_password,
        db_name=db_name,
        database_url=database_url,
    )


settings = _load_settings()


def _load_validation_limits() -> tuple[int, int]:
    """Load and validate note and group limits from the project configuration."""
    with (PROJECT_ROOT / "config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)

    if not isinstance(config, dict):
        raise ValueError("config.yaml must contain a mapping.")

    limits = {}
    for section, key in (
        ("notes", "max_title_length"),
        ("groups", "max_name_length"),
    ):
        section_config = config.get(section)
        if not isinstance(section_config, dict):
            raise ValueError(f"config.yaml must define '{section}' as a mapping.")

        value = section_config.get(key)
        if type(value) is not int or value <= 0:
            raise ValueError(f"config.yaml '{section}.{key}' must be a positive integer.")
        limits[key] = value

    return limits["max_title_length"], limits["max_name_length"]


NOTES_MAX_TITLE_LENGTH, GROUPS_MAX_NAME_LENGTH = _load_validation_limits()