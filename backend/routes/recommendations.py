from flask import Blueprint, jsonify, request

from dtos import (
    EnrichedMovieDTO,
    RecommendationRequestDTO,
    RecommendationsResponseDTO,
    WatchedRecommendationsScaffoldDTO,
)
from services.llm_service import recommend_movies_from_mood
from services.tmdb_service import enrich_movie_list
from services.watchlist_service import get_saved_movies_lookup, get_watched_profile_summary

recommendations_bp = Blueprint("recommendations", __name__, url_prefix="/api/recommendations")


@recommendations_bp.post("")
def create_recommendations():
    req_dto = RecommendationRequestDTO.from_dict(request.get_json(silent=True) or {})
    by_tmdb_id, by_title_year, saved_titles = get_saved_movies_lookup()

    try:
        llm_mode, model_name, llm_recs = recommend_movies_from_mood(
            prompt=req_dto.prompt,
            count=req_dto.count,
            exclude_titles=saved_titles if req_dto.exclude_watchlist else None,
        )
        tmdb_mode, enriched_movies = enrich_movie_list(llm_recs)
    except Exception as exc:
        return jsonify({"error": f"Failed to generate recommendations: {exc}"}), 502

    annotated: list[EnrichedMovieDTO] = []
    for movie in enriched_movies:
        saved_match = None
        if movie.tmdb_id and int(movie.tmdb_id) in by_tmdb_id:
            saved_match = by_tmdb_id[int(movie.tmdb_id)]
        else:
            saved_match = by_title_year.get(
                (movie.title.strip().lower(), movie.release_year)
            )

        annotated.append(
            EnrichedMovieDTO(
                tmdb_id=movie.tmdb_id,
                title=movie.title,
                release_year=movie.release_year,
                poster_url=movie.poster_url,
                backdrop_url=movie.backdrop_url,
                overview=movie.overview,
                genres=movie.genres,
                runtime_minutes=movie.runtime_minutes,
                tmdb_rating=movie.tmdb_rating,
                llm_reason=movie.llm_reason,
                mood_tags=movie.mood_tags,
                metadata_source=movie.metadata_source,
                is_in_watchlist=saved_match is not None,
                watchlist_item=saved_match.to_dict() if saved_match else None,
            )
        )

    response_dto = RecommendationsResponseDTO(
        prompt=req_dto.prompt,
        llm_mode=llm_mode,
        tmdb_mode=tmdb_mode,
        model=model_name,
        recommendations=annotated,
    )
    return jsonify(response_dto.to_dict()), 200


@recommendations_bp.get("/from-watched")
def get_watched_based_recommendations():
    """Scaffolded Phase-2 endpoint for personalized recommendations from watched/rated history."""
    watched_count, rated_count, top_genres = get_watched_profile_summary()

    dto = WatchedRecommendationsScaffoldDTO(
        status="coming_soon",
        feature="watched_based_recommendations",
        title="Taste Profile Recommendations",
        message=(
            "Personalized recommendations driven by your watched films and star ratings "
            "are scaffolded for the next milestone."
        ),
        watched_count=watched_count,
        rated_count=rated_count,
        top_genres=top_genres,
        planned_capabilities=[
            "Analyze your 4-5 star favorites vs lower-rated watches",
            "Extract tone, pacing, director, and genre signals via Claude",
            "Automatically exclude movies already on your watchlist or watched history",
        ],
    )
    return jsonify(dto.to_dict()), 200
