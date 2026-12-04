from dataclasses import asdict, dataclass
from typing import Any

from dtos.common import DTOValidationError


@dataclass(frozen=True)
class RecommendationRequestDTO:
    prompt: str
    count: int = 6
    exclude_watchlist: bool = False

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "RecommendationRequestDTO":
        prompt = str(payload.get("prompt", "")).strip()
        if not prompt:
            raise DTOValidationError("Please describe what you feel like watching.")

        try:
            count = int(payload.get("count", 6))
        except (TypeError, ValueError):
            count = 6
        count = max(1, min(count, 10))

        return cls(
            prompt=prompt,
            count=count,
            exclude_watchlist=bool(payload.get("exclude_watchlist", False)),
        )


@dataclass(frozen=True)
class LLMRecommendationDTO:
    title: str
    year: int | None
    reason: str
    mood_tags: list[str]


@dataclass(frozen=True)
class EnrichedMovieDTO:
    tmdb_id: int | None
    title: str
    release_year: int | None
    poster_url: str | None
    backdrop_url: str | None
    overview: str
    genres: list[str]
    runtime_minutes: int | None
    tmdb_rating: float | None
    llm_reason: str
    mood_tags: list[str]
    metadata_source: str
    is_in_watchlist: bool = False
    watchlist_item: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class RecommendationsResponseDTO:
    prompt: str
    llm_mode: str
    tmdb_mode: str
    model: str
    recommendations: list[EnrichedMovieDTO]

    def to_dict(self) -> dict[str, Any]:
        return {
            "prompt": self.prompt,
            "llm_mode": self.llm_mode,
            "tmdb_mode": self.tmdb_mode,
            "model": self.model,
            "recommendations": [item.to_dict() for item in self.recommendations],
        }


@dataclass(frozen=True)
class WatchedRecommendationsScaffoldDTO:
    status: str
    feature: str
    title: str
    message: str
    watched_count: int
    rated_count: int
    top_genres: list[str]
    planned_capabilities: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
