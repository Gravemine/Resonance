
import logging

from app.services.candidate_discovery import discover_artists
from app.services.recording_discovery import discover_recordings
from app.services.spotify_matching import match_recordings_to_spotify
from app.services.spotify import get_rate_limit_remaining

logger = logging.getLogger(__name__)


async def generate_track_recommendations(
    musical_direction,
    taste: dict,
    max_artists: int = 8,
    max_tracks: int = 20,
) -> dict:

    # Avoid unnecessary discovery requests during a known cooldown.
    retry_after = get_rate_limit_remaining()

    if retry_after > 0:
        logger.warning(
            "Skipping music discovery because Spotify is rate-limited. "
            "Retry in %s seconds.",
            retry_after,
        )

        return {
            "tracks": [],
            "spotify_status": "rate_limited",
            "retry_after_seconds": retry_after,
        }

    search_tags = musical_direction.search_tags
    taste_tags = taste.get("genres", [])

    logger.info(
        "Music discovery search tags: %s",
        search_tags,
    )

    artists = await discover_artists(
        search_queries=search_tags,
        requested_tags=search_tags,
        taste_tags=taste_tags,
        results_per_query=5,
    )

    recordings = await discover_recordings(
        ranked_artists=artists,
        requested_tags=search_tags,
        taste_tags=taste_tags,
        results_per_artist=10,
        max_artists=max_artists,
    )

    logger.info(
        "Discovery results: %s artists, %s recordings",
        len(artists),
        len(recordings),
    )

    tracks = await match_recordings_to_spotify(
        recordings=recordings,
        max_results=max_tracks,
    )

    retry_after = get_rate_limit_remaining()

    if retry_after > 0:
        spotify_status = "rate_limited"
    elif tracks:
        spotify_status = "available"
    else:
        spotify_status = "no_matches"

    return {
        "tracks": tracks,
        "spotify_status": spotify_status,
        "retry_after_seconds": retry_after or None,
    }
