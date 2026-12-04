from dataclasses import asdict, dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any

from dtos.common import DTOValidationError
from models.watchlist_movie import WatchlistMovie

_UNSET = object()


def _format_dt(value: datetime | None) -> str | None:
    if value is None:
        return None
    return value.isoformat() + "Z"


def _parse_optional_int(value: Any, field_name: str, strict: bool = False) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        if strict:
            raise DTOValidationError(f"{field_name} must be an integer.") from exc
        return None


@dataclass(frozen=True)
class WatchlistQueryDTO:
    status: str = "all"
    search: str = ""
    sort: str = "newest"

    @classmethod
    def from_args(cls, args: Any) -> "WatchlistQueryDTO":
        status = str(args.get("status", "all")).strip().lower()
        if status not in {"all", "to_watch", "watched"}:
            status = "all"
        search = str(args.get("search", "")).strip()
        sort = str(args.get("sort", "newest")).strip().lower()
        if sort not in {"newest", "rating", "title"}:
            sort = "newest"
        return cls(status=status, search=search, sort=sort)


@dataclass(frozen=True)
class WatchlistCreateDTO:
    title: str
    tmdb_id: int | None
    release_year: int | None
    poster_url: str | None
    backdrop_url: str | None
    overview: str | None
    genres: list[str]
    runtime_minutes: int | None
    tmdb_rating: float | None
    llm_reason: str | None
    mood_prompt: str | None
    is_watched: bool
    user_rating: int | None
    user_notes: str | None

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "WatchlistCreateDTO":
        title = str(payload.get("title", "")).strip()
        if not title:
            raise DTOValidationError("Movie title is required.")

        tmdb_id = _parse_optional_int(payload.get("tmdb_id"), "tmdb_id", strict=True)
        release_year = _parse_optional_int(payload.get("release_year"), "release_year")
        runtime_minutes = _parse_optional_int(payload.get("runtime_minutes"), "runtime_minutes")

        tmdb_rating_raw = payload.get("tmdb_rating")
        tmdb_rating: float | None = None
        if tmdb_rating_raw is not None and tmdb_rating_raw != "":
            try:
                tmdb_rating = round(float(tmdb_rating_raw), 1)
            except (TypeError, ValueError):
                tmdb_rating = None

        raw_genres = payload.get("genres") or []
        if isinstance(raw_genres, list):
            genres = [str(g).strip() for g in raw_genres if str(g).strip()]
        else:
            genres = [str(raw_genres).strip()] if str(raw_genres).strip() else []

        user_rating = _parse_optional_int(payload.get("user_rating"), "user_rating", strict=True)
        if user_rating is not None and not (1 <= user_rating <= 5):
            raise DTOValidationError("user_rating must be between 1 and 5.")

        return cls(
            title=title[:255],
            tmdb_id=tmdb_id,
            release_year=release_year,
            poster_url=payload.get("poster_url") or None,
            backdrop_url=payload.get("backdrop_url") or None,
            overview=payload.get("overview") or None,
            genres=genres,
            runtime_minutes=runtime_minutes,
            tmdb_rating=tmdb_rating,
            llm_reason=(str(payload.get("llm_reason") or "").strip()[:1000] or None),
            mood_prompt=(str(payload.get("mood_prompt") or "").strip()[:500] or None),
            is_watched=bool(payload.get("is_watched", False)),
            user_rating=user_rating,
            user_notes=(str(payload.get("user_notes") or "").strip()[:1000] or None),
        )


@dataclass(frozen=True)
class WatchlistUpdateDTO:
    is_watched: Any = _UNSET
    user_rating: Any = _UNSET
    user_notes: Any = _UNSET

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "WatchlistUpdateDTO":
        is_watched: Any = _UNSET
        user_rating: Any = _UNSET
        user_notes: Any = _UNSET

        if "is_watched" in payload:
            is_watched = bool(payload["is_watched"])

        if "user_rating" in payload:
            raw_rating = payload["user_rating"]
            if raw_rating is None or raw_rating == "":
                user_rating = None
            else:
                parsed_rating = _parse_optional_int(raw_rating, "user_rating", strict=True)
                if parsed_rating is None or not (1 <= parsed_rating <= 5):
                    raise DTOValidationError("user_rating must be between 1 and 5.")
                user_rating = parsed_rating

        if "user_notes" in payload:
            raw_notes = payload["user_notes"]
            user_notes = str(raw_notes).strip()[:1000] or None if raw_notes is not None else None

        if is_watched is _UNSET and user_rating is _UNSET and user_notes is _UNSET:
            raise DTOValidationError("No valid update fields supplied.")

        return cls(is_watched=is_watched, user_rating=user_rating, user_notes=user_notes)

    @property
    def has_is_watched(self) -> bool:
        return self.is_watched is not _UNSET

    @property
    def has_user_rating(self) -> bool:
        return self.user_rating is not _UNSET

    @property
    def has_user_notes(self) -> bool:
        return self.user_notes is not _UNSET


@dataclass(frozen=True)
class WatchlistItemDTO:
    id: int
    tmdb_id: int | None
    title: str
    release_year: int | None
    poster_url: str | None
    backdrop_url: str | None
    overview: str | None
    genres: list[str]
    runtime_minutes: int | None
    tmdb_rating: float | None
    llm_reason: str | None
    mood_prompt: str | None
    is_watched: bool
    user_rating: int | None
    user_notes: str | None
    watched_at: str | None
    created_at: str | None
    updated_at: str | None

    @classmethod
    def from_model(cls, model: WatchlistMovie) -> "WatchlistItemDTO":
        rating_val = model.tmdb_rating
        if isinstance(rating_val, Decimal):
            rating_float: float | None = float(rating_val)
        elif rating_val is not None:
            rating_float = float(rating_val)
        else:
            rating_float = None

        return cls(
            id=model.id,
            tmdb_id=model.tmdb_id,
            title=model.title,
            release_year=model.release_year,
            poster_url=model.poster_url,
            backdrop_url=model.backdrop_url,
            overview=model.overview,
            genres=model.genres_list,
            runtime_minutes=model.runtime_minutes,
            tmdb_rating=rating_float,
            llm_reason=model.llm_reason,
            mood_prompt=model.mood_prompt,
            is_watched=bool(model.is_watched),
            user_rating=model.user_rating,
            user_notes=model.user_notes,
            watched_at=_format_dt(model.watched_at),
            created_at=_format_dt(model.created_at),
            updated_at=_format_dt(model.updated_at),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class WatchlistStatsDTO:
    total: int
    to_watch: int
    watched: int
    rated_count: int
    average_rating: float | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class WatchlistListResponseDTO:
    items: list[WatchlistItemDTO]
    stats: WatchlistStatsDTO

    def to_dict(self) -> dict[str, Any]:
        return {
            "items": [item.to_dict() for item in self.items],
            "stats": self.stats.to_dict(),
        }
