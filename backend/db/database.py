import re

import pyodbc
from flask import Flask
from sqlalchemy import text

from config import Config
from extensions import db

_SAFE_DB_NAME_RE = re.compile(r"^[A-Za-z0-9_]+$")


def _validate_db_name(name: str) -> str:
    if not _SAFE_DB_NAME_RE.match(name):
        raise ValueError(f"Invalid SQL Server database name: {name!r}")
    return name


def ensure_database_exists() -> None:
    """Create the target MS SQL Server database if it does not exist yet."""
    db_name = _validate_db_name(Config.DB_NAME)
    conn = pyodbc.connect(
        Config.build_odbc_connect_str(database="master"),
        autocommit=True,
        timeout=5,
    )
    try:
        cursor = conn.cursor()
        cursor.execute(
            "IF DB_ID(?) IS NULL EXEC('CREATE DATABASE [' + ? + ']')",
            (db_name, db_name),
        )
    finally:
        conn.close()


def init_db(app: Flask) -> None:
    """Ensure the MS SQL Server database exists and create ORM tables via Flask-SQLAlchemy."""
    ensure_database_exists()
    with app.app_context():
        import models  # noqa: F401  Ensure ORM models are registered before create_all

        db.create_all()


def check_db_health() -> tuple[bool, str | None]:
    """Run a lightweight connectivity probe through the SQLAlchemy session."""
    try:
        db.session.execute(text("SELECT 1"))
        return True, None
    except Exception as exc:
        return False, str(exc)
