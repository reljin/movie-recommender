import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

PLACEHOLDER_VALUES = {
    "",
    "your_anthropic_api_key_here",
    "your_tmdb_api_key_here",
    "your_tmdb_bearer_token_here",
    "changeme",
}


def _clean_secret(value: str | None) -> str:
    if not value:
        return ""
    stripped = value.strip()
    if stripped.lower() in PLACEHOLDER_VALUES:
        return ""
    return stripped


class Config:
    FLASK_ENV: str = os.getenv("FLASK_ENV", "development")
    FLASK_PORT: int = int(os.getenv("FLASK_PORT", "5000"))
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]

    DB_DRIVER: str = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
    DB_SERVER: str = os.getenv("DB_SERVER", r"localhost\SQLEXPRESS")
    DB_NAME: str = os.getenv("DB_NAME", "MovieRecommenderDB")
    DB_TRUSTED_CONNECTION: bool = (
        os.getenv("DB_TRUSTED_CONNECTION", "yes").strip().lower()
        in {"yes", "true", "1"}
    )
    DB_USER: str = os.getenv("DB_USER", "").strip()
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "").strip()

    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SQLALCHEMY_ENGINE_OPTIONS: dict = {
        "pool_pre_ping": True,
    }

    ANTHROPIC_API_KEY: str = _clean_secret(os.getenv("ANTHROPIC_API_KEY"))
    ANTHROPIC_MODEL: str = os.getenv(
        "ANTHROPIC_MODEL", "claude-sonnet-4-20250514"
    ).strip()

    TMDB_API_KEY: str = _clean_secret(os.getenv("TMDB_API_KEY"))
    TMDB_BEARER_TOKEN: str = _clean_secret(os.getenv("TMDB_BEARER_TOKEN"))

    @classmethod
    def build_odbc_connect_str(cls, database: str | None = None) -> str:
        db_target = database or cls.DB_NAME
        parts = [
            f"DRIVER={{{cls.DB_DRIVER}}}",
            f"SERVER={cls.DB_SERVER}",
            f"DATABASE={db_target}",
        ]
        if cls.DB_TRUSTED_CONNECTION:
            parts.append("Trusted_Connection=yes")
        else:
            parts.append(f"UID={cls.DB_USER}")
            parts.append(f"PWD={cls.DB_PASSWORD}")
        parts.append("TrustServerCertificate=yes")
        return ";".join(parts)

    @classmethod
    def get_sqlalchemy_database_uri(cls) -> str:
        override_uri = os.getenv("SQLALCHEMY_DATABASE_URI", "").strip()
        if override_uri:
            return override_uri
        return f"mssql+pyodbc:///?odbc_connect={quote_plus(cls.build_odbc_connect_str())}"

    SQLALCHEMY_DATABASE_URI: str = ""

    @classmethod
    def is_anthropic_configured(cls) -> bool:
        return bool(cls.ANTHROPIC_API_KEY)

    @classmethod
    def is_tmdb_configured(cls) -> bool:
        return bool(cls.TMDB_API_KEY or cls.TMDB_BEARER_TOKEN)


Config.SQLALCHEMY_DATABASE_URI = Config.get_sqlalchemy_database_uri()
