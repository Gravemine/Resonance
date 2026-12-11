
import logging
import httpx

from app.services.musicbrainz import search_artists
from app.services.ranking import calculate_candidate_score

logger = logging.getLogger(__name__)


async def discover_artists(
    search_queries: list[str],
    requested_tags: list[str],
    taste_tags: list[str],
    results_per_query: int = 5,
) -> list[dict]:

    unique_artists = {}

    rejected_without_tags = 0
    rejected_without_matches = 0

    for tag in search_queries:
        query = f'tag:"{tag}"'

        try:
            artists = await search_artists(
                query=query,
                limit=results_per_query,
            )

        except httpx.HTTPStatusError as exc:
            logger.warning(
                "MusicBrainz returned HTTP %s for tag: %s",
                exc.response.status_code,
                tag,
            )
            continue

        except httpx.RequestError as exc:
            logger.warning(
                "MusicBrainz connection failed for tag %s: %s",
                tag,
                exc,
            )
            continue

        for artist in artists:
            artist_id = artist.get("id")

            if not artist_id:
                continue

            artist_tags = artist.get("tags", [])

            if not artist_tags:
                rejected_without_tags += 1
                continue

            ranking = calculate_candidate_score(
                candidate_tags=artist_tags,
                requested_tags=requested_tags,
                taste_tags=taste_tags,
            )

            has_direction_match = bool(
                ranking["matched_requested_tags"]
            )

            has_taste_match = bool(
                ranking["matched_taste_tags"]
            )

            if not has_direction_match and not has_taste_match:
                rejected_without_matches += 1
                continue

            candidate = {
                **artist,
                "ranking": ranking,
                "discovered_by": tag,
                "matched_genre_count": len(
                    ranking["matched_requested_tags"]
                ),
            }

            existing = unique_artists.get(artist_id)

            if (
                existing is None
                or ranking["score"]
                > existing["ranking"]["score"]
            ):
                unique_artists[artist_id] = candidate

            elif existing is not None:
                # Preserve all search tags that discovered this artist.
                previous_tags = existing.get(
                    "discovered_by_tags",
                    [existing["discovered_by"]],
                )

                if tag not in previous_tags:
                    previous_tags.append(tag)

                existing["discovered_by_tags"] = previous_tags

            if "discovered_by_tags" not in candidate:
                candidate["discovered_by_tags"] = [tag]

    ranked_artists = sorted(
        unique_artists.values(),
        key=lambda artist: (
            artist["ranking"]["score"],
            artist["matched_genre_count"],
        ),
        reverse=True,
    )

    logger.info(
        "MusicBrainz artist discovery: %s retained, "
        "%s rejected without tags, "
        "%s rejected without genre or taste matches",
        len(ranked_artists),
        rejected_without_tags,
        rejected_without_matches,
    )

    return ranked_artists
