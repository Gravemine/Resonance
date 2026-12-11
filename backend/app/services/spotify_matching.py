
import logging

from app.services.spotify import (
    search_tracks,
    SpotifyRateLimitError,
)

logger = logging.getLogger(__name__)


def normalise(value: str) -> str:
    return " ".join(value.lower().strip().split())


async def match_recordings_to_spotify(
    recordings: list[dict],
    max_results: int = 20,
) -> list[dict]:

    matched_tracks = []
    seen_tracks = set()
    seen_recordings = set()

    for recording in recordings:
        title = recording.get("title")
        artists = recording.get("artists", [])

        if not title or not artists:
            continue

        artist_name = artists[0]
        query = f'track:"{title}" artist:"{artist_name}"'

        try:
            spotify_results = await search_tracks(
                query=query,
                limit=5,
            )

        except SpotifyRateLimitError as exc:
            logger.warning(
                "Spotify rate limit active. "
                "Stopping matching. Retry in approximately %.0f seconds.",
                exc.retry_after,
            )
            break

        except Exception:
            logger.exception(
                "Spotify search failed for %s",
                title,
            )
            continue

        for track in spotify_results:
            track_id = track.get("id")

            if not track_id or track_id in seen_tracks:
                continue

            recording_key = (
                normalise(title),
                normalise(artist_name),
            )

            if recording_key in seen_recordings:
                continue

            if normalise(track.get("title", "")) != normalise(title):
                continue

            spotify_artists = {
                normalise(artist)
                for artist in track.get("artists", [])
            }

            if normalise(artist_name) not in spotify_artists:
                continue

            seen_tracks.add(track_id)
            seen_recordings.add(recording_key)

            matched_tracks.append({
                **track,
                "musicbrainz_id": recording.get("id"),
                "discovery": recording.get("discovery", {}),
            })

            if len(matched_tracks) >= max_results:
                return matched_tracks

    return matched_tracks
