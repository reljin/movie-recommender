from datetime import datetime, timezone

from sqlalchemy import case, func, or_

from dtos import (
    ConflictError,
    NotFoundError,
    WatchlistCreateDTO,
    WatchlistItemDTO,
    WatchlistListResponseDTO,
    WatchlistQueryDTO,
    WatchlistStatsDTO,
    WatchlistUpdateDTO,
)
from extensions import db
from models import WatchlistMovie


def _utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def get_watchlist_stats() -> WatchlistStatsDTO:
    row = db.session.query(
        func.count(WatchlistMovie.id).label("total"),
        func.coalesce(
            func.sum(case((WatchlistMovie.is_watched == False, 1), else_=0)),  # noqa: E712
            0,
        ).label("to_watch"),
        func.coalesce(
            func.sum(case((WatchlistMovie.is_watched == True, 1), else_=0)),  # noqa: E712
            0,
        ).label("watched"),
        func.coalesce(
            func.sum(case((WatchlistMovie.user_rating.isnot(None), 1), else_=0)),
            0,
        ).label("rated_count"),
        func.avg(db.cast(WatchlistMovie.user_rating, db.Float)).label("avg_user_rating"),
    ).one()

    return WatchlistStatsDTO(
        total=int(row.total or 0),
        to_watch=int(row.to_watch or 0),
        watched=int(row.watched or 0),
        rated_count=int(row.rated_count or 0),
        average_rating=round(float(row.avg_user_rating), 1)
        if row.avg_user_rating is not None
        else None,
    )


def list_watchlist(query_dto: WatchlistQueryDTO) -> WatchlistListResponseDTO:
    query = WatchlistMovie.query

    if query_dto.status == "to_watch":
        query = query.filter(WatchlistMovie.is_watched == False)  # noqa: E712
    elif query_dto.status == "watched":
        query = query.filter(WatchlistMovie.is_watched == True)  # noqa: E712

    if query_dto.search:
        like_term = f"%{query_dto.search}%"
        query = query.filter(
            or_(
                WatchlistMovie.title.ilike(like_term),
                WatchlistMovie.genres.ilike(like_term),
                WatchlistMovie.llm_reason.ilike(like_term),
            )
        )

    if query_dto.sort == "rating":
        query = query.order_by(
            func.coalesce(WatchlistMovie.user_rating, 0).desc(),
            func.coalesce(WatchlistMovie.tmdb_rating, 0).desc(),
            WatchlistMovie.created_at.desc(),
        )
    elif query_dto.sort == "title":
        query = query.order_by(WatchlistMovie.title.asc())
    else:
        query = query.order_by(WatchlistMovie.created_at.desc(), WatchlistMovie.id.desc())

    records = query.all()
    items = [WatchlistItemDTO.from_model(record) for record in records]
    stats = get_watchlist_stats()
    return WatchlistListResponseDTO(items=items, stats=stats)


def get_saved_movies_lookup() -> tuple[
    dict[int, WatchlistItemDTO],
    dict[tuple[str, int | None], WatchlistItemDTO],
    list[str],
]:
    by_tmdb_id: dict[int, WatchlistItemDTO] = {}
    by_title_year: dict[tuple[str, int | None], WatchlistItemDTO] = {}
    titles: list[str] = []

    for model in WatchlistMovie.query.all():
        dto = WatchlistItemDTO.from_model(model)
        titles.append(dto.title)
        if dto.tmdb_id is not None:
            by_tmdb_id[int(dto.tmdb_id)] = dto
        by_title_year[(dto.title.strip().lower(), dto.release_year)] = dto

    return by_tmdb_id, by_title_year, titles


def add_movie_to_watchlist(dto: WatchlistCreateDTO) -> WatchlistItemDTO:
    if dto.tmdb_id is not None:
        existing = WatchlistMovie.query.filter_by(tmdb_id=dto.tmdb_id).first()
    else:
        query = WatchlistMovie.query.filter(
            func.lower(WatchlistMovie.title) == dto.title.lower()
        )
        if dto.release_year is None:
            query = query.filter(WatchlistMovie.release_year.is_(None))
        else:
            query = query.filter(WatchlistMovie.release_year == dto.release_year)
        existing = query.first()

    if existing:
        raise ConflictError(
            "Movie is already in your watchlist.",
            item=WatchlistItemDTO.from_model(existing).to_dict(),
        )

    now = _utc_now()
    movie = WatchlistMovie(
        tmdb_id=dto.tmdb_id,
        title=dto.title,
        release_year=dto.release_year,
        poster_url=dto.poster_url,
        backdrop_url=dto.backdrop_url,
        overview=dto.overview,
        runtime_minutes=dto.runtime_minutes,
        tmdb_rating=dto.tmdb_rating,
        llm_reason=dto.llm_reason,
        mood_prompt=dto.mood_prompt,
        is_watched=dto.is_watched,
        user_rating=dto.user_rating,
        user_notes=dto.user_notes,
        watched_at=now if dto.is_watched else None,
        created_at=now,
        updated_at=now,
    )
    movie.genres_list = dto.genres

    db.session.add(movie)
    db.session.commit()
    db.session.refresh(movie)
    return WatchlistItemDTO.from_model(movie)


def update_watchlist_movie(movie_id: int, dto: WatchlistUpdateDTO) -> WatchlistItemDTO:
    movie = db.session.get(WatchlistMovie, movie_id)
    if not movie:
        raise NotFoundError("Movie not found in watchlist.")

    now = _utc_now()

    if dto.has_is_watched:
        movie.is_watched = bool(dto.is_watched)
        if movie.is_watched:
            movie.watched_at = movie.watched_at or now
        else:
            movie.watched_at = None

    if dto.has_user_rating:
        movie.user_rating = dto.user_rating

    if dto.has_user_notes:
        movie.user_notes = dto.user_notes

    movie.updated_at = now
    db.session.commit()
    db.session.refresh(movie)
    return WatchlistItemDTO.from_model(movie)


def delete_watchlist_movie(movie_id: int) -> None:
    movie = db.session.get(WatchlistMovie, movie_id)
    if not movie:
        raise NotFoundError("Movie not found in watchlist.")

    db.session.delete(movie)
    db.session.commit()


def get_watched_profile_summary() -> tuple[int, int, list[str]]:
    watched_movies = WatchlistMovie.query.filter(WatchlistMovie.is_watched == True).all()  # noqa: E712
    watched_count = len(watched_movies)
    rated_count = sum(1 for m in watched_movies if m.user_rating is not None)

    genre_counts: dict[str, int] = {}
    for movie in watched_movies:
        for genre in movie.genres_list:
            genre_counts[genre] = genre_counts.get(genre, 0) + 1

    top_genres = [
        name
        for name, _ in sorted(genre_counts.items(), key=lambda pair: (-pair[1], pair[0]))[:4]
    ]
    return watched_count, rated_count, top_genres
