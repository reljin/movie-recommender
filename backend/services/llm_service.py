import json
import re
from typing import Any

from anthropic import Anthropic

from config import Config
from dtos import LLMRecommendationDTO

MOCK_MOOD_LIBRARY: list[dict[str, Any]] = [
    {
        "keywords": ["sci-fi", "scifi", "space", "mind-bending", "mind", "time", "matrix", "cerebral", "future", "90s", "twist"],
        "movies": [
            {
                "title": "Arrival",
                "year": 2016,
                "reason": "A deeply emotional, cerebral sci-fi mystery about language and time that rewards careful attention without relying on loud action.",
                "mood_tags": ["Cerebral", "Emotional", "Sci-Fi"],
            },
            {
                "title": "Ex Machina",
                "year": 2014,
                "reason": "Tense, sleek, and claustrophobic—this sharp AI chamber thriller keeps you questioning every character's motives.",
                "mood_tags": ["Tense", "Mind-Bending", "Sleek"],
            },
            {
                "title": "Dark City",
                "year": 1998,
                "reason": "A moody neo-noir sci-fi gem from the late 90s with shifting realities, shadowed streets, and an unforgettable mystery.",
                "mood_tags": ["90s", "Neo-Noir", "Mind-Bending"],
            },
            {
                "title": "Coherence",
                "year": 2013,
                "reason": "Starts as an intimate dinner party and spirals into one of the smartest low-budget parallel-reality puzzles ever filmed.",
                "mood_tags": ["Puzzle", "Indie", "Suspense"],
            },
            {
                "title": "Blade Runner 2049",
                "year": 2017,
                "reason": "Hypnotic pacing, staggering cinematography, and a poignant meditation on memory and identity.",
                "mood_tags": ["Atmospheric", "Visceral", "Sci-Fi"],
            },
            {
                "title": "12 Monkeys",
                "year": 1995,
                "reason": "Gritty, eccentric 90s time-travel paranoia anchored by unforgettable performances and a tight tragic loop.",
                "mood_tags": ["90s", "Time Travel", "Gritty"],
            },
        ],
    },
    {
        "keywords": ["cozy", "rainy", "mystery", "whodunit", "detective", "autumn", "comfort", "clever", "twist", "murder"],
        "movies": [
            {
                "title": "Knives Out",
                "year": 2019,
                "reason": "Warm knit sweaters, a creaky mansion, razor-sharp wit, and a delightfully twisty whodunit that feels pure comfort.",
                "mood_tags": ["Cozy", "Whodunit", "Witty"],
            },
            {
                "title": "The Grand Budapest Hotel",
                "year": 2014,
                "reason": "A storybook caper bursting with whimsical charm, dry humor, and meticulous pastel-and-velvet visuals.",
                "mood_tags": ["Whimsical", "Stylish", "Comfort"],
            },
            {
                "title": "Clue",
                "year": 1985,
                "reason": "Fast-paced, endlessly quotable, and set on a stormy night inside a classic manor—pure rainy-day fun.",
                "mood_tags": ["Rainy-Day", "Comedy", "Mystery"],
            },
            {
                "title": "See How They Run",
                "year": 2022,
                "reason": "A breezy, affectionate 1950s London theater murder mystery with playful banter and cozy period charm.",
                "mood_tags": ["Breezy", "Period", "Mystery"],
            },
            {
                "title": "Catch Me If You Can",
                "year": 2002,
                "reason": "Effortlessly entertaining cat-and-mouse charm with retro style and surprising warmth underneath.",
                "mood_tags": ["Charming", "Caper", "Nostalgic"],
            },
            {
                "title": "Paddington 2",
                "year": 2017,
                "reason": "Surprisingly clever heist-adjacent storytelling wrapped in unmatched kindness, warmth, and visual delight.",
                "mood_tags": ["Heartwarming", "Cozy", "Delightful"],
            },
        ],
    },
    {
        "keywords": ["dark", "comedy", "thriller", "satire", "parasite", "intense", "crime", "heist", "noir"],
        "movies": [
            {
                "title": "Parasite",
                "year": 2019,
                "reason": "Blends pitch-black social comedy with escalating suspense so seamlessly you never know which genre is driving next.",
                "mood_tags": ["Dark Comedy", "Thriller", "Sharp"],
            },
            {
                "title": "In Bruges",
                "year": 2008,
                "reason": "Hilariously bleak dialogue meets unexpected soulfulness as two hitmen hide out in a fairytale Belgian town.",
                "mood_tags": ["Dark Humor", "Crime", "Bittersweet"],
            },
            {
                "title": "Fargo",
                "year": 1996,
                "reason": "Snow-covered midwestern politeness collides with catastrophically bad crime decisions in classic Coen style.",
                "mood_tags": ["Crime", "Satire", "Classic"],
            },
            {
                "title": "Nightcrawler",
                "year": 2014,
                "reason": "Hypnotic neon-lit Los Angeles tension led by an unnervingly charismatic antihero.",
                "mood_tags": ["Noir", "Satire", "Tense"],
            },
            {
                "title": "The Nice Guys",
                "year": 2016,
                "reason": "Buddy-cop chemistry at peak form—hilarious, sun-drenched 70s noir with genuine detective twists.",
                "mood_tags": ["Funny", "70s Noir", "Buddy"],
            },
            {
                "title": "Prisoners",
                "year": 2013,
                "reason": "Relentless, rain-soaked thriller tension with powerhouse performances that refuse to let go.",
                "mood_tags": ["Gripping", "Dark", "Suspense"],
            },
        ],
    },
    {
        "keywords": ["emotional", "cry", "drama", "heartfelt", "sports", "underdog", "inspiring", "life", "family"],
        "movies": [
            {
                "title": "Past Lives",
                "year": 2023,
                "reason": "Quietly devastating and tender, exploring fate, timing, and the lives we almost lived.",
                "mood_tags": ["Tender", "Bittersweet", "Reflective"],
            },
            {
                "title": "Moneyball",
                "year": 2011,
                "reason": "A razor-sharp underdog story driven by crackling dialogue, quiet heartbreak, and against-the-odds conviction.",
                "mood_tags": ["Underdog", "Smart", "Inspiring"],
            },
            {
                "title": "Whiplash",
                "year": 2014,
                "reason": "Electrifying obsession and relentless rhythm that feels as intense as any championship fight.",
                "mood_tags": ["Intense", "Music", "Driven"],
            },
            {
                "title": "Good Will Hunting",
                "year": 1997,
                "reason": "Warm, raw, and deeply human—all about loyalty, healing, and stepping past self-imposed walls.",
                "mood_tags": ["Heartfelt", "Classic", "Emotional"],
            },
            {
                "title": "Warrior",
                "year": 2011,
                "reason": "An explosive underdog sports drama whose real knockout punch is the fractured family story at its core.",
                "mood_tags": ["Underdog", "Cathartic", "Drama"],
            },
            {
                "title": "Aftersun",
                "year": 2022,
                "reason": "Sun-faded nostalgia and memory woven into one of the most moving father-daughter portraits in years.",
                "mood_tags": ["Nostalgic", "Poetic", "Emotional"],
            },
        ],
    },
    {
        "keywords": ["horror", "scary", "creepy", "spooky", "ghost", "folk", "halloween", "supernatural"],
        "movies": [
            {
                "title": "Get Out",
                "year": 2017,
                "reason": "Smart, darkly funny, and dread-soaked social horror that keeps tightening the screws until the final frame.",
                "mood_tags": ["Smart Horror", "Tense", "Clever"],
            },
            {
                "title": "Hereditary",
                "year": 2018,
                "reason": "Unflinching family grief turned into suffocating, unforgettable dread.",
                "mood_tags": ["Dread", "Psychological", "Intense"],
            },
            {
                "title": "The Others",
                "year": 2001,
                "reason": "Foggy, candlelit gothic atmosphere that chills you with mood and shadow rather than cheap jump scares.",
                "mood_tags": ["Gothic", "Atmospheric", "Ghost Story"],
            },
            {
                "title": "Talk to Me",
                "year": 2022,
                "reason": "Fast, modern supernatural horror with a gripping premise and visceral, unsettling energy.",
                "mood_tags": ["Supernatural", "Modern", "Chilling"],
            },
            {
                "title": "It Follows",
                "year": 2014,
                "reason": "Dreamlike synth score and creeping paranoia that makes every quiet background figure terrifying.",
                "mood_tags": ["Synth", "Creepy", "Stylish"],
            },
            {
                "title": "The Lighthouse",
                "year": 2019,
                "reason": "Storm-battered madness in stark black-and-white—equal parts eerie folklore and darkly funny spiral.",
                "mood_tags": ["Atmospheric", "Mythic", "Unsettling"],
            },
        ],
    },
    {
        "keywords": ["animated", "animation", "anime", "ghibli", "fantasy", "adventure", "magical", "chill"],
        "movies": [
            {
                "title": "Spirited Away",
                "year": 2001,
                "reason": "Pure hand-drawn wonder—cozy, surreal, and brimming with unforgettable spirits and quiet magic.",
                "mood_tags": ["Magical", "Cozy", "Timeless"],
            },
            {
                "title": "Spider-Man: Into the Spider-Verse",
                "year": 2018,
                "reason": "Kinetic, colorful, and overflowing with heart, humor, and groundbreaking visual style.",
                "mood_tags": ["Vibrant", "Energetic", "Heartfelt"],
            },
            {
                "title": "The Mitchells vs. the Machines",
                "year": 2021,
                "reason": "Chaotic, genuinely hilarious family road-trip comedy with big heart and inventive animation.",
                "mood_tags": ["Funny", "Family", "Upbeat"],
            },
            {
                "title": "Your Name.",
                "year": 2016,
                "reason": "Luminous animation paired with a sweeping, emotional time-crossed connection you feel long after credits roll.",
                "mood_tags": ["Romantic", "Lush", "Emotional"],
            },
            {
                "title": "Fantastic Mr. Fox",
                "year": 2009,
                "reason": "Crisp autumn tones, dry wit, and charming stop-motion rebellion that feels like a warm mug of cider.",
                "mood_tags": ["Autumnal", "Witty", "Stop-Motion"],
            },
            {
                "title": "Howl's Moving Castle",
                "year": 2004,
                "reason": "Sweeping romance, cozy hearthside moments, and whimsical steampunk magic.",
                "mood_tags": ["Dreamy", "Romantic", "Cozy"],
            },
        ],
    },
]


def _try_parse_json(candidate: str) -> Any | None:
    for text_variant in (candidate, re.sub(r",\s*([}\]])", r"\1", candidate)):
        try:
            return json.loads(text_variant, strict=False)
        except json.JSONDecodeError:
            continue
    return None


def _extract_json_payload(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    parsed = _try_parse_json(cleaned)
    if parsed is None:
        brace_match = re.search(r"\{[\s\S]*\}", cleaned)
        if brace_match:
            parsed = _try_parse_json(brace_match.group(0))

    if parsed is None:
        bracket_match = re.search(r"\[[\s\S]*\]", cleaned)
        if bracket_match:
            parsed = _try_parse_json(bracket_match.group(0))

    if parsed is None:
        raise ValueError("Anthropic response did not contain valid JSON.")

    if isinstance(parsed, list):
        return {"recommendations": parsed}
    if not isinstance(parsed, dict) or not isinstance(parsed.get("recommendations"), list):
        raise ValueError("Anthropic JSON must contain a 'recommendations' list.")
    return parsed


def mock_recommend_movies(
    prompt: str,
    count: int = 6,
    exclude_titles: list[str] | None = None,
) -> tuple[str, str, list[LLMRecommendationDTO]]:
    """Return mood-matched mock recommendations when ANTHROPIC_API_KEY is not configured."""
    lowered = prompt.lower()
    excluded = {t.strip().lower() for t in (exclude_titles or []) if t}

    scored_buckets: list[tuple[int, int, dict[str, Any]]] = []
    for idx, bucket in enumerate(MOCK_MOOD_LIBRARY):
        score = sum(1 for kw in bucket["keywords"] if kw in lowered)
        scored_buckets.append((score, -idx, bucket))

    scored_buckets.sort(reverse=True)

    selected: list[LLMRecommendationDTO] = []
    seen_titles: set[str] = set()

    for _, _, bucket in scored_buckets:
        for movie in bucket["movies"]:
            key = movie["title"].lower()
            if key in excluded or key in seen_titles:
                continue
            seen_titles.add(key)
            selected.append(
                LLMRecommendationDTO(
                    title=movie["title"],
                    year=movie.get("year"),
                    reason=movie.get("reason", ""),
                    mood_tags=list(movie.get("mood_tags", [])),
                )
            )
            if len(selected) >= count:
                break
        if len(selected) >= count:
            break

    return "mock", "mock-mood-engine", selected[:count]


def recommend_movies_from_mood(
    prompt: str,
    count: int = 6,
    exclude_titles: list[str] | None = None,
) -> tuple[str, str, list[LLMRecommendationDTO]]:
    """Generate movie recommendations via Anthropic Claude, or mock fallback if unconfigured."""
    cleaned_prompt = prompt.strip()
    if not cleaned_prompt:
        raise ValueError("Prompt must not be empty.")

    if not Config.is_anthropic_configured():
        return mock_recommend_movies(cleaned_prompt, count=count, exclude_titles=exclude_titles)

    client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
    exclusion_clause = ""
    if exclude_titles:
        sample = ", ".join(exclude_titles[:30])
        exclusion_clause = f"\nAvoid recommending these already-saved titles: {sample}."

    system_prompt = (
        "You are an expert film curator. Based on the user's mood, vibe, or movie request, "
        f"recommend exactly {count} distinct, real feature films that strongly match what they feel like watching.\n"
        "Respond ONLY with strictly valid RFC 8259 JSON matching this schema:\n"
        '{"recommendations": [{"title": "Exact Official Movie Title", "year": 2019, '
        '"reason": "1-2 concise sentences explaining why it fits this specific mood.", '
        '"mood_tags": ["Tag1", "Tag2", "Tag3"]}]}\n'
        "Rules: Do not include markdown fences or commentary outside the JSON. "
        "Never use unescaped double quotes inside string values (use single quotes if needed), and do not include trailing commas."
    )

    user_message = f"What I feel like watching: {cleaned_prompt}{exclusion_clause}"

    response = client.messages.create(
        model=Config.ANTHROPIC_MODEL,
        max_tokens=1600,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )

    text_blocks = [
        block.text for block in response.content if getattr(block, "type", None) == "text"
    ]
    raw_text = "\n".join(text_blocks)
    payload = _extract_json_payload(raw_text)

    normalized: list[LLMRecommendationDTO] = []
    for item in payload["recommendations"][:count]:
        title = str(item.get("title", "")).strip()
        if not title:
            continue
        year_val = item.get("year")
        try:
            year_int = int(year_val) if year_val is not None else None
        except (TypeError, ValueError):
            year_int = None

        tags = item.get("mood_tags") or []
        if not isinstance(tags, list):
            tags = []

        normalized.append(
            LLMRecommendationDTO(
                title=title,
                year=year_int,
                reason=str(item.get("reason", "")).strip(),
                mood_tags=[str(t).strip() for t in tags[:3] if str(t).strip()],
            )
        )

    return "anthropic", Config.ANTHROPIC_MODEL, normalized
