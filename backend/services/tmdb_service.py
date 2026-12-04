from typing import Any

import requests

from config import Config
from dtos import EnrichedMovieDTO, LLMRecommendationDTO

TMDB_API_BASE = "https://api.themoviedb.org/3"
TMDB_POSTER_BASE = "https://image.tmdb.org/t/p/w500"
TMDB_BACKDROP_BASE = "https://image.tmdb.org/t/p/w1280"

_genre_cache: dict[int, str] = {}

MOCK_MOVIE_METADATA: dict[str, dict[str, Any]] = {
    "arrival": {
        "tmdb_id": 329865,
        "release_year": 2016,
        "tmdb_rating": 7.9,
        "runtime_minutes": 116,
        "genres": ["Drama", "Science Fiction", "Mystery"],
        "overview": "Taking place after alien crafts land around the globe, an expert linguist is recruited by the military to determine whether they come in peace or are a threat.",
    },
    "ex machina": {
        "tmdb_id": 264660,
        "release_year": 2014,
        "tmdb_rating": 7.6,
        "runtime_minutes": 108,
        "genres": ["Drama", "Science Fiction", "Thriller"],
        "overview": "A young programmer is selected to participate in a ground-breaking experiment in synthetic intelligence by evaluating the human qualities of a highly advanced humanoid A.I.",
    },
    "dark city": {
        "tmdb_id": 2666,
        "release_year": 1998,
        "tmdb_rating": 7.3,
        "runtime_minutes": 100,
        "genres": ["Mystery", "Science Fiction"],
        "overview": "A man struggles with memories of his past, including a wife he cannot remember, in a nightmarish world with no sun.",
    },
    "coherence": {
        "tmdb_id": 220289,
        "release_year": 2013,
        "tmdb_rating": 7.2,
        "runtime_minutes": 89,
        "genres": ["Thriller", "Science Fiction"],
        "overview": "On the night of an astronomical anomaly, eight friends at a dinner party experience a troubling chain of reality-bending events.",
    },
    "blade runner 2049": {
        "tmdb_id": 335984,
        "release_year": 2017,
        "tmdb_rating": 7.6,
        "runtime_minutes": 164,
        "genres": ["Science Fiction", "Drama"],
        "overview": "A young blade runner's discovery of a long-buried secret leads him to track down former blade runner Rick Deckard.",
    },
    "12 monkeys": {
        "tmdb_id": 63,
        "release_year": 1995,
        "tmdb_rating": 7.6,
        "runtime_minutes": 129,
        "genres": ["Science Fiction", "Thriller", "Mystery"],
        "overview": "In a future world devastated by disease, a convict is sent back in time to gather information about the man-made virus that wiped out most of the population.",
    },
    "knives out": {
        "tmdb_id": 546554,
        "release_year": 2019,
        "tmdb_rating": 7.8,
        "runtime_minutes": 130,
        "genres": ["Comedy", "Crime", "Mystery"],
        "overview": "When renowned crime novelist Harlan Thrombey is found dead at his estate just after his 85th birthday, the inquisitive Detective Benoit Blanc is mysteriously enlisted to investigate.",
    },
    "the grand budapest hotel": {
        "tmdb_id": 120467,
        "release_year": 2014,
        "tmdb_rating": 8.0,
        "runtime_minutes": 100,
        "genres": ["Comedy", "Drama"],
        "overview": "The adventures of Gustave H, a legendary concierge at a famous European hotel, and Zero Moustafa, the lobby boy who becomes his most trusted friend.",
    },
    "clue": {
        "tmdb_id": 15196,
        "release_year": 1985,
        "tmdb_rating": 7.2,
        "runtime_minutes": 97,
        "genres": ["Comedy", "Mystery", "Crime"],
        "overview": "Six guests are anonymously invited to a strange mansion for dinner, but after their host is killed, they must cooperate with the staff to identify the murderer.",
    },
    "see how they run": {
        "tmdb_id": 766475,
        "release_year": 2022,
        "tmdb_rating": 6.5,
        "runtime_minutes": 98,
        "genres": ["Mystery", "Comedy", "Thriller"],
        "overview": "In the West End of 1950s London, plans for a movie version of a smash-hit play come to an abrupt halt after a pivotal member of the crew is murdered.",
    },
    "catch me if you can": {
        "tmdb_id": 640,
        "release_year": 2002,
        "tmdb_rating": 8.0,
        "runtime_minutes": 141,
        "genres": ["Drama", "Crime"],
        "overview": "A seasoned FBI agent pursues Frank Abagnale Jr., who before his 19th birthday successfully forged millions of dollars' worth of checks.",
    },
    "paddington 2": {
        "tmdb_id": 346648,
        "release_year": 2017,
        "tmdb_rating": 7.5,
        "runtime_minutes": 104,
        "genres": ["Adventure", "Comedy", "Family"],
        "overview": "Paddington settles in with the Brown family in Windsor Gardens and picks up odd jobs to buy a unique pop-up book for Aunt Lucy—until the book is stolen.",
    },
    "parasite": {
        "tmdb_id": 496243,
        "release_year": 2019,
        "tmdb_rating": 8.5,
        "runtime_minutes": 133,
        "genres": ["Comedy", "Thriller", "Drama"],
        "overview": "All unemployed, Ki-taek's family takes peculiar interest in the wealthy and glamorous Parks for their livelihood until they get entangled in an unexpected incident.",
    },
    "in bruges": {
        "tmdb_id": 8321,
        "release_year": 2008,
        "tmdb_rating": 7.5,
        "runtime_minutes": 107,
        "genres": ["Comedy", "Drama", "Crime"],
        "overview": "Ray and Ken, two hit men, are in Bruges, Belgium, waiting for their next mission, while wrestling with guilt and surreal local encounters.",
    },
    "fargo": {
        "tmdb_id": 275,
        "release_year": 1996,
        "tmdb_rating": 7.9,
        "runtime_minutes": 98,
        "genres": ["Crime", "Drama", "Thriller"],
        "overview": "Jerry, a small-town Minnesota car salesman, hires two thugs to kidnap his wife in a scheme that spirals rapidly out of control.",
    },
    "nightcrawler": {
        "tmdb_id": 242582,
        "release_year": 2014,
        "tmdb_rating": 7.7,
        "runtime_minutes": 118,
        "genres": ["Crime", "Drama", "Thriller"],
        "overview": "When Lou Bloom, a driven man desperate for work, muscles into the world of L.A. crime journalism, he blurs the line between observer and participant.",
    },
    "the nice guys": {
        "tmdb_id": 290250,
        "release_year": 2016,
        "tmdb_rating": 7.1,
        "runtime_minutes": 116,
        "genres": ["Comedy", "Crime", "Action"],
        "overview": "A private eye investigates the apparent suicide of a fading star in 1970s Los Angeles and uncovers a sprawling conspiracy.",
    },
    "prisoners": {
        "tmdb_id": 146233,
        "release_year": 2013,
        "tmdb_rating": 8.1,
        "runtime_minutes": 153,
        "genres": ["Drama", "Thriller", "Crime"],
        "overview": "When Keller Dover's daughter and her friend go missing, he takes matters into his own hands as the police pursue multiple leads.",
    },
    "past lives": {
        "tmdb_id": 666277,
        "release_year": 2023,
        "tmdb_rating": 7.8,
        "runtime_minutes": 106,
        "genres": ["Drama", "Romance"],
        "overview": "Nora and Hae Sung, two deeply connected childhood friends, are wrested apart after Nora's family emigrates from South Korea—and reunite decades later in New York.",
    },
    "moneyball": {
        "tmdb_id": 60308,
        "release_year": 2011,
        "tmdb_rating": 7.3,
        "runtime_minutes": 134,
        "genres": ["Drama"],
        "overview": "Oakland A's general manager Billy Beane challenges baseball orthodoxy by assembling a competitive team on a shoestring budget using computer-generated analysis.",
    },
    "whiplash": {
        "tmdb_id": 244786,
        "release_year": 2014,
        "tmdb_rating": 8.4,
        "runtime_minutes": 107,
        "genres": ["Drama", "Music"],
        "overview": "Under the direction of a ruthless instructor, a talented young drummer begins to pursue perfection at any cost.",
    },
    "good will hunting": {
        "tmdb_id": 489,
        "release_year": 1997,
        "tmdb_rating": 8.2,
        "runtime_minutes": 127,
        "genres": ["Drama"],
        "overview": "Will Hunting has a genius-level IQ but chooses to work as a janitor at MIT until a therapist helps him confront his past.",
    },
    "warrior": {
        "tmdb_id": 59440,
        "release_year": 2011,
        "tmdb_rating": 7.9,
        "runtime_minutes": 140,
        "genres": ["Drama", "Action"],
        "overview": "The youngest son of an alcoholic former boxer returns home, where he's trained by his father for competition in a mixed martial arts tournament.",
    },
    "aftersun": {
        "tmdb_id": 965150,
        "release_year": 2022,
        "tmdb_rating": 7.7,
        "runtime_minutes": 102,
        "genres": ["Drama"],
        "overview": "Sophie reflects on the shared joy and private melancholy of a holiday she took with her father twenty years earlier.",
    },
    "get out": {
        "tmdb_id": 419430,
        "release_year": 2017,
        "tmdb_rating": 7.6,
        "runtime_minutes": 104,
        "genres": ["Mystery", "Thriller", "Horror"],
        "overview": "Chris and his girlfriend Rose go upstate to visit her parents for the weekend, where an unsettling series of discoveries leads him to a disturbing truth.",
    },
    "hereditary": {
        "tmdb_id": 493922,
        "release_year": 2018,
        "tmdb_rating": 7.3,
        "runtime_minutes": 128,
        "genres": ["Horror", "Mystery", "Thriller"],
        "overview": "When Ellen, the matriarch of the Graham family, passes away, her daughter's family begins to unravel cryptic and terrifying secrets about their ancestry.",
    },
    "the others": {
        "tmdb_id": 1933,
        "release_year": 2001,
        "tmdb_rating": 7.6,
        "runtime_minutes": 101,
        "genres": ["Horror", "Mystery", "Thriller"],
        "overview": "Grace is a religious woman who lives in an old house kept dark because her two children have a rare sensitivity to light—until new servants arrive.",
    },
    "talk to me": {
        "tmdb_id": 1008042,
        "release_year": 2022,
        "tmdb_rating": 7.2,
        "runtime_minutes": 95,
        "genres": ["Horror", "Thriller"],
        "overview": "When a group of friends discover how to conjure spirits using an embalmed hand, they become hooked on the new thrill until one of them goes too far.",
    },
    "it follows": {
        "tmdb_id": 270303,
        "release_year": 2014,
        "tmdb_rating": 6.6,
        "runtime_minutes": 101,
        "genres": ["Horror", "Mystery"],
        "overview": "After a strange encounter, a young woman is plagued by strange visions and the inescapable sense that someone, or something, is following her.",
    },
    "the lighthouse": {
        "tmdb_id": 503919,
        "release_year": 2019,
        "tmdb_rating": 7.5,
        "runtime_minutes": 109,
        "genres": ["Drama", "Fantasy", "Thriller"],
        "overview": "Two lighthouse keepers try to maintain their sanity while living on a remote and mysterious New England island in the 1890s.",
    },
    "spirited away": {
        "tmdb_id": 129,
        "release_year": 2001,
        "tmdb_rating": 8.5,
        "runtime_minutes": 125,
        "genres": ["Animation", "Family", "Fantasy"],
        "overview": "A young girl wanders into a world ruled by gods, witches, and spirits, where humans are changed into beasts.",
    },
    "spider-man: into the spider-verse": {
        "tmdb_id": 324857,
        "release_year": 2018,
        "tmdb_rating": 8.4,
        "runtime_minutes": 117,
        "genres": ["Animation", "Action", "Adventure"],
        "overview": "Miles Morales becomes the Spider-Man of his universe and must join with five spider-powered individuals from other dimensions to stop a threat.",
    },
    "the mitchells vs. the machines": {
        "tmdb_id": 501929,
        "release_year": 2021,
        "tmdb_rating": 7.9,
        "runtime_minutes": 114,
        "genres": ["Animation", "Adventure", "Comedy"],
        "overview": "A quirky, dysfunctional family's road trip is upended when they find themselves in the middle of the robot apocalypse.",
    },
    "your name.": {
        "tmdb_id": 372058,
        "release_year": 2016,
        "tmdb_rating": 8.5,
        "runtime_minutes": 106,
        "genres": ["Animation", "Romance", "Drama"],
        "overview": "High schoolers Mitsuha and Taki are complete strangers living separate lives until they mysteriously begin switching bodies.",
    },
    "fantastic mr. fox": {
        "tmdb_id": 10315,
        "release_year": 2009,
        "tmdb_rating": 7.8,
        "runtime_minutes": 87,
        "genres": ["Adventure", "Animation", "Comedy"],
        "overview": "The Fox family tries to settle down in a quiet life, but Mr. Fox can't resist one last raid on three mean neighboring farmers.",
    },
    "howl's moving castle": {
        "tmdb_id": 4935,
        "release_year": 2004,
        "tmdb_rating": 8.4,
        "runtime_minutes": 119,
        "genres": ["Fantasy", "Animation", "Adventure"],
        "overview": "Sophie, a quiet young hat-maker, is cursed with an old body by a spiteful witch and seeks refuge inside a wizard's walking castle.",
    },
}


def _tmdb_request(session: requests.Session, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    req_params = dict(params or {})
    headers = {"Accept": "application/json"}
    if Config.TMDB_BEARER_TOKEN:
        headers["Authorization"] = f"Bearer {Config.TMDB_BEARER_TOKEN}"
    elif Config.TMDB_API_KEY:
        req_params["api_key"] = Config.TMDB_API_KEY

    resp = session.get(f"{TMDB_API_BASE}{path}", params=req_params, headers=headers, timeout=8)
    resp.raise_for_status()
    return resp.json()


def _get_genre_map(session: requests.Session) -> dict[int, str]:
    global _genre_cache
    if _genre_cache:
        return _genre_cache
    try:
        data = _tmdb_request(session, "/genre/movie/list", {"language": "en-US"})
        _genre_cache = {int(g["id"]): str(g["name"]) for g in data.get("genres", [])}
    except Exception:
        _genre_cache = {}
    return _genre_cache


def mock_enrich_movies(
    recommendations: list[LLMRecommendationDTO],
) -> tuple[str, list[EnrichedMovieDTO]]:
    """Enrich recommendations using built-in mock metadata when TMDb API key is absent."""
    enriched: list[EnrichedMovieDTO] = []
    for rec in recommendations:
        title = rec.title or "Untitled"
        key = title.lower().strip()
        meta = MOCK_MOVIE_METADATA.get(key)
        year = rec.year or (meta["release_year"] if meta else None)

        enriched.append(
            EnrichedMovieDTO(
                tmdb_id=meta["tmdb_id"] if meta else None,
                title=title,
                release_year=year,
                poster_url=None,
                backdrop_url=None,
                overview=meta["overview"]
                if meta
                else rec.reason or "A curated film pick matched to your current mood.",
                genres=list(meta["genres"]) if meta else list(rec.mood_tags or ["Feature Film"]),
                runtime_minutes=meta["runtime_minutes"] if meta else None,
                tmdb_rating=meta["tmdb_rating"] if meta else None,
                llm_reason=rec.reason,
                mood_tags=list(rec.mood_tags),
                metadata_source="mock",
            )
        )

    return "mock", enriched


def enrich_movie_list(
    recommendations: list[LLMRecommendationDTO],
) -> tuple[str, list[EnrichedMovieDTO]]:
    """Fetch exact posters, ratings, overviews, and genres from TMDb API (or mock fallback)."""
    if not Config.is_tmdb_configured():
        return mock_enrich_movies(recommendations)

    session = requests.Session()
    genre_map = _get_genre_map(session)
    enriched: list[EnrichedMovieDTO] = []

    for rec in recommendations:
        title = rec.title.strip()
        year = rec.year
        if not title:
            continue

        match = None
        try:
            search_params: dict[str, Any] = {
                "query": title,
                "include_adult": "false",
                "language": "en-US",
            }
            if year:
                search_params["year"] = year

            search_data = _tmdb_request(session, "/search/movie", search_params)
            results = search_data.get("results") or []

            if not results and year:
                search_params.pop("year", None)
                search_data = _tmdb_request(session, "/search/movie", search_params)
                results = search_data.get("results") or []

            if results:
                match = results[0]
        except Exception:
            match = None

        if not match:
            _, fallback_items = mock_enrich_movies([rec])
            fallback = fallback_items[0]
            enriched.append(
                EnrichedMovieDTO(
                    tmdb_id=fallback.tmdb_id,
                    title=fallback.title,
                    release_year=fallback.release_year,
                    poster_url=fallback.poster_url,
                    backdrop_url=fallback.backdrop_url,
                    overview=fallback.overview,
                    genres=fallback.genres,
                    runtime_minutes=fallback.runtime_minutes,
                    tmdb_rating=fallback.tmdb_rating,
                    llm_reason=fallback.llm_reason,
                    mood_tags=fallback.mood_tags,
                    metadata_source="tmdb_not_found_fallback",
                )
            )
            continue

        tmdb_id = match.get("id")
        details: dict[str, Any] = {}
        if tmdb_id:
            try:
                details = _tmdb_request(session, f"/movie/{tmdb_id}", {"language": "en-US"})
            except Exception:
                details = {}

        release_date = details.get("release_date") or match.get("release_date") or ""
        parsed_year = year
        if len(release_date) >= 4 and release_date[:4].isdigit():
            parsed_year = int(release_date[:4])

        poster_path = details.get("poster_path") or match.get("poster_path")
        backdrop_path = details.get("backdrop_path") or match.get("backdrop_path")

        if details.get("genres"):
            genres = [g["name"] for g in details["genres"] if g.get("name")]
        else:
            genres = [
                genre_map[gid]
                for gid in (match.get("genre_ids") or [])
                if gid in genre_map
            ]

        vote_avg = details.get("vote_average", match.get("vote_average"))
        rating = round(float(vote_avg), 1) if vote_avg else None

        enriched.append(
            EnrichedMovieDTO(
                tmdb_id=tmdb_id,
                title=details.get("title") or match.get("title") or title,
                release_year=parsed_year,
                poster_url=f"{TMDB_POSTER_BASE}{poster_path}" if poster_path else None,
                backdrop_url=f"{TMDB_BACKDROP_BASE}{backdrop_path}" if backdrop_path else None,
                overview=details.get("overview") or match.get("overview") or "",
                genres=genres,
                runtime_minutes=details.get("runtime"),
                tmdb_rating=rating,
                llm_reason=rec.reason,
                mood_tags=list(rec.mood_tags),
                metadata_source="tmdb",
            )
        )

    return "tmdb", enriched
