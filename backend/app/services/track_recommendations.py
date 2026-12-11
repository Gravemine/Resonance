
from app.services.spotify import search_tracks


async def find_recommended_tracks(
    search_queries: list[str],
    limit_per_query: int = 5,
) -> list[dict]:
    """Find real Spotify tracks using AI-generated search queries."""

    unique_tracks = {}

    for query in search_queries:
        tracks = await search_tracks(
            query=query,
            limit=limit_per_query,
        )

        for track in tracks:
            track_id = track["id"]

            if track_id not in unique_tracks:
                unique_tracks[track_id] = track

    return list(unique_tracks.values())
