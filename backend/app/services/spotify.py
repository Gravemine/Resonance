
import os
import time
import asyncio
import logging
import json

from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

TOKEN_URL = "https://accounts.spotify.com/api/token"
SEARCH_URL = "https://api.spotify.com/v1/search"

# Persistent cooldown storage.
DATA_DIR = Path(__file__).resolve().parents[2] / "data"
COOLDOWN_FILE = DATA_DIR / "spotify_rate_limit.json"

_cached_token = None
_token_expires_at = 0.0
_token_lock = asyncio.Lock()


def load_rate_limit() -> float:
    """Restore Spotify cooldown from disk."""

    try:
        if not COOLDOWN_FILE.exists():
            return 0.0

        with COOLDOWN_FILE.open("r") as file:
            data = json.load(file)

        expires_at = float(data.get("expires_at", 0))

        if expires_at <= time.time():
            return 0.0

        logger.warning(
            "Restored Spotify cooldown. Approximately %s seconds remaining.",
            int(expires_at - time.time()),
        )

        return expires_at

    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        logger.exception("Could not restore Spotify cooldown.")
        return 0.0


_rate_limit_until = load_rate_limit()


def save_rate_limit(expires_at: float) -> None:
    """Persist Spotify cooldown to disk."""

    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)

        temporary_file = COOLDOWN_FILE.with_suffix(".tmp")

        with temporary_file.open("w") as file:
            json.dump({"expires_at": expires_at}, file)

        os.replace(temporary_file, COOLDOWN_FILE)

    except OSError:
        logger.exception("Could not save Spotify cooldown.")


class SpotifyRateLimitError(Exception):
    def __init__(self, retry_after: float):
        self.retry_after = retry_after
        super().__init__(
            f"Spotify rate limited requests. Retry in {retry_after:.0f} seconds."
        )


def get_rate_limit_remaining() -> int:
    """Return remaining Spotify cooldown in seconds."""

    remaining = _rate_limit_until - time.time()
    return max(0, int(remaining + 0.999))


async def get_access_token() -> str:
    global _cached_token, _token_expires_at

    if _cached_token and time.monotonic() < _token_expires_at - 60:
        return _cached_token

    async with _token_lock:
        if _cached_token and time.monotonic() < _token_expires_at - 60:
            return _cached_token

        client_id = os.getenv("SPOTIFY_CLIENT_ID")
        client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")

        if not client_id or not client_secret:
            raise RuntimeError("Spotify credentials are missing.")

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                TOKEN_URL,
                auth=(client_id, client_secret),
                data={"grant_type": "client_credentials"},
            )
            response.raise_for_status()

        token_data = response.json()

        _cached_token = token_data["access_token"]
        _token_expires_at = (
            time.monotonic() + int(token_data.get("expires_in", 3600))
        )

        return _cached_token


async def search_tracks(
    query: str,
    limit: int = 10,
    market: str = "CY",
) -> list[dict]:
    global _rate_limit_until

    remaining = get_rate_limit_remaining()

    if remaining > 0:
        raise SpotifyRateLimitError(remaining)

    token = await get_access_token()

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(
            SEARCH_URL,
            headers={"Authorization": f"Bearer {token}"},
            params={
                "q": query,
                "type": "track",
                "limit": limit,
                "market": market,
            },
        )

        if response.status_code == 429:
            try:
                error_data = response.json()
            except ValueError:
                error_data = {}

            error_info = error_data.get("error", {})

            if not isinstance(error_info, dict):
                error_info = {}

            logger.error(
                "Spotify 429 details: reason=%s, message=%s",
                error_info.get("reason"),
                error_info.get("message"),
            )

            retry_after = response.headers.get("Retry-After")

            try:
                wait_seconds = float(retry_after)
            except (TypeError, ValueError):
                wait_seconds = 60.0

            wait_seconds = max(1.0, wait_seconds)

            _rate_limit_until = time.time() + wait_seconds
            save_rate_limit(_rate_limit_until)

            raise SpotifyRateLimitError(wait_seconds)

        response.raise_for_status()

    data = response.json()
    tracks = data.get("tracks", {}).get("items", [])

    results = []

    for track in tracks:
        album = track.get("album", {})
        images = album.get("images", [])
        artists = track.get("artists", [])

        results.append({
            "id": track["id"],
            "title": track["name"],
            "artists": [artist["name"] for artist in artists],
            "album": album.get("name"),
            "image": images[0]["url"] if images else None,
            "spotify_url": track.get("external_urls", {}).get("spotify"),
            "uri": track.get("uri"),
        })

    return results
