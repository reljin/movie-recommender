import json
from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Index, text

from extensions import db


def _utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class WatchlistMovie(db.Model):
    """SQLAlchemy ORM model representing a saved/watched movie in MS SQL Server."""

    __tablename__ = "watchlist_movies"
    __table_args__ = (
        CheckConstraint(
            "user_rating IS NULL OR (user_rating >= 1 AND user_rating <= 5)",
            name="CK_watchlist_user_rating",
        ),
        Index(
            "IX_watchlist_movies_tmdb_id",
            "tmdb_id",
            unique=True,
            mssql_where=text("tmdb_id IS NOT NULL"),
        ),
        Index(
            "IX_watchlist_movies_is_watched_created",
            "is_watched",
            "created_at",
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    tmdb_id = db.Column(db.Integer, nullable=True)
    title = db.Column(db.Unicode(255), nullable=False)
    release_year = db.Column(db.Integer, nullable=True)
    poster_url = db.Column(db.Unicode(1000), nullable=True)
    backdrop_url = db.Column(db.Unicode(1000), nullable=True)
    overview = db.Column(db.UnicodeText, nullable=True)
    genres = db.Column(db.Unicode(500), nullable=True)
    runtime_minutes = db.Column(db.Integer, nullable=True)
    tmdb_rating = db.Column(db.Numeric(3, 1), nullable=True)
    llm_reason = db.Column(db.Unicode(1000), nullable=True)
    mood_prompt = db.Column(db.Unicode(500), nullable=True)
    is_watched = db.Column(db.Boolean, nullable=False, default=False, server_default=text("0"))
    user_rating = db.Column(db.SmallInteger, nullable=True)
    user_notes = db.Column(db.Unicode(1000), nullable=True)
    watched_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=_utc_now,
        server_default=text("SYSUTCDATETIME()"),
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=_utc_now,
        onupdate=_utc_now,
        server_default=text("SYSUTCDATETIME()"),
    )

    @property
    def genres_list(self) -> list[str]:
        if not self.genres:
            return []
        try:
            parsed = json.loads(self.genres)
            if isinstance(parsed, list):
                return [str(item) for item in parsed]
        except json.JSONDecodeError:
            pass
        return [g.strip() for g in self.genres.split(",") if g.strip()]

    @genres_list.setter
    def genres_list(self, values: list[str] | None) -> None:
        cleaned = [str(g).strip() for g in (values or []) if str(g).strip()]
        self.genres = json.dumps(cleaned)[:500]

    def __repr__(self) -> str:
        return f"<WatchlistMovie id={self.id} title={self.title!r}>"
