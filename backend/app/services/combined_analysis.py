
import json
import logging
import re

import httpx

from app.schemas.recommendation import RecommendationResponse

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:3b"


VALID_MUSIC_TAGS = {
    "post-metal",
    "post-rock",
    "sludge",
    "sludge metal",
    "drone",
    "drone metal",
    "blackgaze",
    "doom metal",
    "death-doom metal",
    "gothic metal",
    "progressive metal",
    "progressive rock",
    "alternative metal",
    "heavy metal",
    "ambient",
    "dark ambient",
    "shoegaze",
    "black metal",
    "post-black metal",
    "atmospheric black metal",
    "stoner metal",
    "stoner rock",
    "noise rock",
    "experimental metal",
    "industrial metal",
    "post-punk",
    "noise",
    "avant-garde metal",
    "psychedelic rock",
    "alternative rock",
}


SYSTEM_PROMPT = """
You are Resonance, an intelligent music discovery assistant.

Analyse the user's current mood and musical preferences
in ONE response.

Return two sections:
1. mood_analysis
2. musical_direction

MOOD ANALYSIS:
- Identify emotions explicitly communicated by the user.
- Determine energy level: low, moderate or high.
- Determine emotional valence: negative, neutral or positive.
- Identify desired listening experiences.
- Describe suitable musical characteristics.
- Never diagnose mental health conditions.
- Do not assume exhaustion automatically means sadness.

MUSICAL TASTE:
- The user may have an empty taste profile.
- If no genres or favourite songs are provided, do not
  invent preferences or favourite artists.
- Base recommendations primarily on the current request.
- Explicitly requested genres take priority over taste profile.
- Taste may influence additional recommendations but must
  never override or contradict the current request.
- Allow relevant musical discovery.

MUSICAL DIRECTION:
- Preserve every genre explicitly requested by the user.
- Never classify a requested genre as something to avoid.
- Only list a genre as something to avoid if the user
  explicitly expresses dislike or rejection of it.
- Describe suitable musical characteristics.
- Never put the same characteristic in both lists.
- Keep both lists concise and meaningful.
- Suggest plausible additional musical directions.
- Keep discovery_direction broad and concise.
- Do not assume genres have fixed emotional meanings.

MUSIC DISCOVERY SEARCH TAGS:
- Generate 5 to 8 established musical genres or subgenres.
- Always include the genres explicitly requested by the user.
- Additional suggestions must be related to the current request.
- Use only recognised genre names.
- Never include moods, emotions, instruments,
  production techniques or general descriptions.
- Do not use words such as melancholic, atmospheric,
  slow-building or distorted guitars as search tags.
- Prefer specific genres over broad genres.
- Do not include example artists or explanations.
- Examples: post-metal, post-rock, sludge metal,
  drone metal, blackgaze, doom metal.

SPOTIFY SEARCH QUERIES:
- Generate 3 to 5 distinct search queries.
- Keep these separate from MusicBrainz search tags.
- Never invent song or artist names.

REASONING:
Explain why these musical directions suit the
user's current request and available preferences.

Return only valid JSON matching the provided schema.
"""


def genre_pattern(genre: str) -> re.Pattern:
    """Create a case-insensitive pattern for a genre name."""

    escaped = re.escape(genre)
    escaped = escaped.replace(r"\ ", r"\s+")

    return re.compile(
        rf"(?<!\w){escaped}(?!\w)",
        re.IGNORECASE,
    )


def is_negated(description: str, position: int) -> bool:
    """Check whether a genre is immediately preceded by negation."""

    preceding_text = description[:position]

    return bool(
        re.search(
            r"(?:\bnot\b|\bno\b|\bwithout\b|"
            r"\bavoid(?:ing)?\b|\bexcluding\b|"
            r"\bexcept\b|\bdislike\b|"
            r"\bdon't want\b|\bdo not want\b)\s*$",
            preceding_text,
            re.IGNORECASE,
        )
    )


def extract_requested_genres(description: str) -> list[str]:
    """Extract explicitly requested genres from user text."""

    matches = []
    occupied_spans = []

    # Match longer genre names first so that
    # 'sludge metal' takes priority over 'sludge'.
    genres = sorted(
        VALID_MUSIC_TAGS,
        key=len,
        reverse=True,
    )

    for genre in genres:
        pattern = genre_pattern(genre)

        for match in pattern.finditer(description):

            start, end = match.span()

            # Avoid overlapping matches.
            overlaps = any(
                start < existing_end and end > existing_start
                for existing_start, existing_end in occupied_spans
            )

            if overlaps:
                continue

            if is_negated(description, start):
                continue

            matches.append((start, genre))
            occupied_spans.append((start, end))

    matches.sort(key=lambda item: item[0])

    return list(dict.fromkeys(
        genre for _, genre in matches
    ))


def clean_characteristics(
    characteristics: list[str],
) -> list[str]:
    """Remove empty entries and case-insensitive duplicates."""

    cleaned = []
    seen = set()

    for characteristic in characteristics:
        value = characteristic.strip()

        if not value:
            continue

        normalised = value.casefold()

        if normalised in seen:
            continue

        seen.add(normalised)
        cleaned.append(value)

    return cleaned


def same_genre_family(
    characteristic: str,
    requested_genre: str,
) -> bool:
    """Check whether a characteristic refers to a requested genre."""

    characteristic_words = set(
        re.findall(r"[a-z0-9]+", characteristic.casefold())
    )

    requested_words = set(
        re.findall(r"[a-z0-9]+", requested_genre.casefold())
    )

    return bool(
        characteristic_words
        and requested_words
        and (
            characteristic_words.issubset(requested_words)
            or requested_words.issubset(characteristic_words)
        )
    )


def validate_musical_characteristics(
    direction,
    requested_genres: list[str],
) -> None:
    """Prevent requested genres from appearing in the avoid list."""

    direction.preferred_characteristics = clean_characteristics(
        direction.preferred_characteristics
    )

    direction.characteristics_to_avoid = clean_characteristics(
        direction.characteristics_to_avoid
    )

    # Make sure explicitly requested genres are represented
    # as preferred characteristics.
    for genre in requested_genres:
        already_present = any(
            genre_pattern(genre).search(item)
            for item in direction.preferred_characteristics
        )

        if not already_present:
            direction.preferred_characteristics.append(genre)

    original_avoid = direction.characteristics_to_avoid

    direction.characteristics_to_avoid = [
        item
        for item in original_avoid
        if not any(
            same_genre_family(item, genre)
            for genre in requested_genres
        )
    ]

    removed = len(original_avoid) - len(
        direction.characteristics_to_avoid
    )

    if removed:
        logger.warning(
            "Removed %s characteristics contradicting requested genres",
            removed,
        )


async def analyse_and_create_direction(
    description: str,
    taste: dict,
) -> RecommendationResponse:

    # Identify the user's explicit genres independently of Qwen.
    requested_genres = extract_requested_genres(description)

    logger.info(
        "Explicitly requested genres: %s",
        requested_genres,
    )

    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "format": RecommendationResponse.model_json_schema(),
        "options": {
            "temperature": 0.2,
            "num_ctx": 4096,
        },
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": json.dumps({
                    "current_request": description,
                    "explicitly_requested_genres": requested_genres,
                    "musical_taste": taste,
                }),
            },
        ],
    }

    async with httpx.AsyncClient(timeout=600.0) as client:
        response = await client.post(
            OLLAMA_URL,
            json=payload,
        )
        response.raise_for_status()

    result = response.json()
    content = result["message"]["content"]

    analysis = RecommendationResponse.model_validate(
        json.loads(content)
    )

    direction = analysis.musical_direction

    # Protect explicitly requested genres.
    validate_musical_characteristics(
        direction,
        requested_genres,
    )

    # Validate Qwen's suggested search tags.
    original_tags = direction.search_tags

    validated_tags = []

    for tag in original_tags:
        normalised = tag.strip().lower()

        if normalised in VALID_MUSIC_TAGS:
            if normalised not in validated_tags:
                validated_tags.append(normalised)

    # Explicitly requested genres always take priority.
    # Qwen's valid additional suggestions come afterwards.
    final_tags = list(dict.fromkeys(
        requested_genres + validated_tags
    ))

    direction.search_tags = final_tags

    logger.info(
        "Requested genres: %s",
        requested_genres,
    )

    logger.info(
        "Validated %s of %s Qwen search tags",
        len(validated_tags),
        len(original_tags),
    )

    print("\n--- EXPLICITLY REQUESTED GENRES ---")
    for genre in requested_genres:
        print("-", genre)

    print("\n--- FINAL MUSIC DISCOVERY SEARCH TAGS ---")
    for tag in final_tags:
        print("-", tag)

    return analysis
