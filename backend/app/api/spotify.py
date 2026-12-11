
from fastapi import APIRouter, HTTPException, Query
import httpx

from app.services.spotify import search_tracks

router = APIRouter(
    prefix="/api/spotify",
    tags=["Spotify"],
)


@router.get("/search")
async def spotify_search(
    q: str = Query(min_length=1, max_length=200),
    limit: int = Query(default=10, ge=1, le=10),
):
    try:
        tracks = await search_tracks(
            query=q,
            limit=limit,
        )

        return {
            "total": len(tracks),
            "tracks": tracks,
        }

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="Spotify returned an error.",
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to Spotify.",
        )
