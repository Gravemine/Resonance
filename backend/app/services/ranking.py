
import re


NON_MUSICAL_TAGS = {
    "british",
    "english",
    "england",
    "uk",
    "united kingdom",
    "britannique",
    "oxford",
    "bootleg",
    "parlophone",
    "successor",
}

# Recommendation weights
DIRECTION_WEIGHT = 0.60
TASTE_WEIGHT = 0.40


def normalise_tag(tag: str) -> str:
    """Normalise punctuation and spacing for exact tag matching."""
    normalised = tag.lower().strip()
    normalised = re.sub(r"[_-]+", " ", normalised)
    normalised = re.sub(r"[^a-z0-9 ]+", "", normalised)
    return re.sub(r"\s+", " ", normalised).strip()


def is_useful_tag(tag: str) -> bool:
    """Reject empty and known non-musical metadata tags."""
    normalised = normalise_tag(tag)

    return bool(normalised) and normalised not in NON_MUSICAL_TAGS


def get_matching_tags(
    target_tags: list[str],
    candidate_tags: list[str],
) -> list[str]:
    """Return requested tags that have an exact candidate match."""

    candidate_set = {
        normalise_tag(tag)
        for tag in candidate_tags
        if is_useful_tag(tag)
    }

    matches = []

    for tag in target_tags:
        if not is_useful_tag(tag):
            continue

        normalised = normalise_tag(tag)

        if normalised in candidate_set and tag not in matches:
            matches.append(tag)

    return matches


def calculate_tag_similarity(
    target_tags: list[str],
    candidate_tags: list[str],
) -> float:
    """
    Calculate exact genre coverage.

    Each requested genre contributes equally.
    Partial word matches do not count.
    """

    targets = {
        normalise_tag(tag)
        for tag in target_tags
        if is_useful_tag(tag)
    }

    if not targets:
        return 0.0

    matches = {
        normalise_tag(tag)
        for tag in candidate_tags
        if is_useful_tag(tag)
    }

    matched_count = len(targets & matches)

    return round(matched_count / len(targets), 3)


def calculate_candidate_score(
    candidate_tags: list[str],
    requested_tags: list[str],
    taste_tags: list[str],
) -> dict:
    """Score an artist or recording against direction and taste."""

    useful_candidate_tags = [
        tag for tag in candidate_tags
        if is_useful_tag(tag)
    ]

    useful_requested_tags = [
        tag for tag in requested_tags
        if is_useful_tag(tag)
    ]

    useful_taste_tags = [
        tag for tag in taste_tags
        if is_useful_tag(tag)
    ]

    matched_requested_tags = get_matching_tags(
        useful_requested_tags,
        useful_candidate_tags,
    )

    matched_taste_tags = get_matching_tags(
        useful_taste_tags,
        useful_candidate_tags,
    )

    mood_score = calculate_tag_similarity(
        useful_requested_tags,
        useful_candidate_tags,
    )

    taste_score = calculate_tag_similarity(
        useful_taste_tags,
        useful_candidate_tags,
    )

    has_direction_data = bool(
        useful_requested_tags and useful_candidate_tags
    )

    has_taste_data = bool(
        useful_taste_tags and useful_candidate_tags
    )

    if has_direction_data and has_taste_data:
        final_score = (
            mood_score * DIRECTION_WEIGHT
            + taste_score * TASTE_WEIGHT
        )
    elif has_direction_data:
        final_score = mood_score
    elif has_taste_data:
        final_score = taste_score
    else:
        final_score = 0.0

    return {
        "score": round(final_score, 3),
        "mood_score": round(mood_score, 3),
        "taste_score": round(taste_score, 3),
        "metadata_available": has_direction_data or has_taste_data,
        "usable_tag_count": len(useful_candidate_tags),
        "matched_requested_tags": matched_requested_tags,
        "matched_taste_tags": matched_taste_tags,
    }
