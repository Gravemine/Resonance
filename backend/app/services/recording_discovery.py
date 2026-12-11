
import logging
import httpx

from app.services.musicbrainz import (
    search_recordings,
    lookup_recording_tags,
)
from app.services.ranking import calculate_candidate_score

logger = logging.getLogger(__name__)


async def discover_recordings(
    ranked_artists,
    requested_tags,
    taste_tags,
    results_per_artist=5,
    max_artists=8,
):
    unique_recordings = {}

    skipped_without_tags = 0
    skipped_without_matches = 0
    failed_tag_lookups = 0

    musicbrainz_unavailable = False

    for artist in ranked_artists[:max_artists]:
        if musicbrainz_unavailable:
            break

        artist_id = artist.get("id")
        artist_name = artist.get("name", "Unknown artist")

        if not artist_id:
            continue

        try:
            recordings = await search_recordings(
                query=f"arid:{artist_id}",
                limit=results_per_artist,
            )

        except httpx.HTTPStatusError as exc:
            logger.warning(
                "MusicBrainz returned HTTP %s for %s",
                exc.response.status_code,
                artist_name,
            )

            if exc.response.status_code in (429, 503):
                musicbrainz_unavailable = True

            continue

        except httpx.RequestError as exc:
            logger.warning(
                "MusicBrainz connection failed for %s: %s",
                artist_name,
                exc,
            )
            continue

        except RuntimeError as exc:
            logger.warning(
                "MusicBrainz temporarily unavailable: %s",
                exc,
            )
            musicbrainz_unavailable = True
            break

        for recording in recordings:
            recording_id = recording.get("id")

            if not recording_id:
                continue

            try:
                recording_tags = await lookup_recording_tags(
                    recording_id
                )

            except httpx.HTTPStatusError as exc:
                failed_tag_lookups += 1

                logger.warning(
                    "Recording tag lookup failed for %s: HTTP %s",
                    recording.get("title"),
                    exc.response.status_code,
                )

                if exc.response.status_code in (429, 503):
                    musicbrainz_unavailable = True
                    break

                continue

            except httpx.RequestError as exc:
                failed_tag_lookups += 1
                logger.warning(
                    "Recording tag lookup connection failed for %s: %s",
                    recording.get("title"),
                    exc,
                )
                continue

            except RuntimeError as exc:
                failed_tag_lookups += 1
                logger.warning(
                    "MusicBrainz temporarily unavailable: %s",
                    exc,
                )
                musicbrainz_unavailable = True
                break

            except Exception:
                failed_tag_lookups += 1
                logger.exception(
                    "Unexpected tag lookup error for %s",
                    recording.get("title"),
                )
                continue

            if not recording_tags:
                skipped_without_tags += 1
                continue

            ranking = calculate_candidate_score(
                candidate_tags=recording_tags,
                requested_tags=requested_tags,
                taste_tags=taste_tags,
            )

            if ranking["score"] <= 0:
                skipped_without_matches += 1
                continue

            ranking["raw_score"] = ranking["score"]
            ranking["metadata_confidence"] = 1.0

            candidate = {
                **recording,
                "recording_tags": recording_tags,
                "discovery": {
                    "artist_name": artist_name,
                    "artist_score": artist.get(
                        "ranking", {}
                    ).get("score", 0),
                    "ranking": ranking,
                    "metadata_scope": "recording-level",
                },
            }

            existing = unique_recordings.get(recording_id)

            if (
                existing is None
                or ranking["score"]
                > existing["discovery"]["ranking"]["score"]
            ):
                unique_recordings[recording_id] = candidate

        if musicbrainz_unavailable:
            logger.warning(
                "Stopping recording discovery because "
                "MusicBrainz is temporarily unavailable."
            )
            break

    ranked_recordings = sorted(
        unique_recordings.values(),
        key=lambda item: item["discovery"]["ranking"]["score"],
        reverse=True,
    )

    logger.info(
        "MusicBrainz recording discovery: %s retained, "
        "%s skipped without recording tags, "
        "%s skipped without genre matches, "
        "%s failed tag lookups, "
        "service unavailable: %s",
        len(ranked_recordings),
        skipped_without_tags,
        skipped_without_matches,
        failed_tag_lookups,
        musicbrainz_unavailable,
    )

    return ranked_recordings
