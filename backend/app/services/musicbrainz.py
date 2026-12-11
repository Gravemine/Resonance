
import asyncio
import json
import logging
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

MUSICBRAINZ_URL = "https://musicbrainz.org/ws/2"

HEADERS = {
    "User-Agent": "Resonance/0.1.0 (music-discovery-project)",
    "Accept": "application/json",
}

# Cache configuration
CACHE_TTL = 86400
STALE_CACHE_TTL = 2592000
MAX_CACHE_ENTRIES = 500

# MusicBrainz request protection
MIN_REQUEST_INTERVAL = 1.1
REQUEST_TIMEOUT = 20.0
MAX_ATTEMPTS = 2
SERVICE_COOLDOWN = 60

CACHE_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "musicbrainz_cache.json"
)

_cache = {}

_request_lock = asyncio.Lock()
_last_request_time = 0.0

_service_cooldown_until = 0.0
_service_cooldown_error = None


def _get_retry_after_seconds(value: str | None) -> float:
    """Parse Retry-After as seconds or an HTTP date."""

    if not value:
        return SERVICE_COOLDOWN

    try:
        return max(0.0, float(value))
    except ValueError:
        pass

    try:
        retry_date = parsedate_to_datetime(value)

        if retry_date.tzinfo is None:
            retry_date = retry_date.replace(tzinfo=timezone.utc)

        remaining = (
            retry_date - datetime.now(timezone.utc)
        ).total_seconds()

        return max(0.0, remaining)

    except (TypeError, ValueError, OverflowError):
        return SERVICE_COOLDOWN


def _load_cache():
    global _cache

    try:
        if CACHE_FILE.exists():
            with CACHE_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                _cache = data

            logger.info(
                "Loaded %s MusicBrainz cache entries",
                len(_cache),
            )

    except (OSError, json.JSONDecodeError) as exc:
        logger.warning(
            "Could not load MusicBrainz cache: %s",
            exc,
        )


def _save_cache():
    try:
        CACHE_FILE.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temporary_file = CACHE_FILE.with_suffix(".tmp")

        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(_cache, file)

        temporary_file.replace(CACHE_FILE)

    except OSError as exc:
        logger.warning(
            "Could not save MusicBrainz cache: %s",
            exc,
        )


def _make_cache_key(endpoint: str, params: dict) -> str:
    return endpoint + ":" + json.dumps(
        params,
        sort_keys=True,
    )


def _has_results(endpoint: str, data: dict) -> bool:
    result_key = {
        "artist": "artists",
        "recording": "recordings",
    }.get(endpoint)

    if result_key is None:
        return True

    return bool(data.get(result_key))


def _get_stale_cache(cached, endpoint):
    if not cached:
        return None

    age = time.time() - cached.get("time", 0)

    if age >= STALE_CACHE_TTL:
        return None

    logger.warning(
        "Using cached MusicBrainz %s results (%.1f hours old).",
        endpoint,
        age / 3600,
    )

    return cached["data"]


async def _request_json(endpoint: str, params: dict) -> dict:
    global _last_request_time
    global _service_cooldown_until
    global _service_cooldown_error

    cache_key = _make_cache_key(endpoint, params)
    cached = _cache.get(cache_key)

    # Return fresh cached results immediately.
    if cached:
        age = time.time() - cached.get("time", 0)

        if age < CACHE_TTL:
            logger.info(
                "MusicBrainz cache hit: %s",
                endpoint,
            )
            return cached["data"]

    # Avoid requests during a service outage.
    if time.monotonic() < _service_cooldown_until:
        stale_data = _get_stale_cache(cached, endpoint)

        if stale_data is not None:
            return stale_data

        if _service_cooldown_error is not None:
            raise _service_cooldown_error

        raise RuntimeError(
            "MusicBrainz is temporarily unavailable."
        )

    url = f"{MUSICBRAINZ_URL}/{endpoint}"
    last_error = None

    for attempt in range(MAX_ATTEMPTS):
        try:
            async with _request_lock:
                elapsed = time.monotonic() - _last_request_time

                if elapsed < MIN_REQUEST_INTERVAL:
                    await asyncio.sleep(
                        MIN_REQUEST_INTERVAL - elapsed
                    )

                async with httpx.AsyncClient(
                    timeout=REQUEST_TIMEOUT
                ) as client:
                    response = await client.get(
                        url,
                        params=params,
                        headers=HEADERS,
                    )

                _last_request_time = time.monotonic()

            response.raise_for_status()
            data = response.json()

            # Successful requests reset outage protection.
            _service_cooldown_until = 0.0
            _service_cooldown_error = None

            # Cache only useful results.
            if _has_results(endpoint, data):
                _cache[cache_key] = {
                    "time": time.time(),
                    "data": data,
                }

                if len(_cache) > MAX_CACHE_ENTRIES:
                    oldest_key = min(
                        _cache,
                        key=lambda key: _cache[key].get(
                            "time", 0
                        ),
                    )

                    _cache.pop(oldest_key, None)

                _save_cache()

            else:
                logger.info(
                    "MusicBrainz returned no results for %s. "
                    "Response not cached.",
                    endpoint,
                )

            return data

        except httpx.HTTPStatusError as exc:
            last_error = exc
            status = exc.response.status_code

            # Stop requests during rate limiting or server overload.
            if status in (429, 503):
                retry_after = _get_retry_after_seconds(
                    exc.response.headers.get("Retry-After")
                )

                cooldown = max(
                    SERVICE_COOLDOWN,
                    retry_after,
                )

                _service_cooldown_until = (
                    time.monotonic() + cooldown
                )
                _service_cooldown_error = exc

                logger.warning(
                    "MusicBrainz returned HTTP %s. "
                    "Pausing new requests for %.1f seconds.",
                    status,
                    cooldown,
                )

                break

            if status not in (502, 504):
                break

            if attempt < MAX_ATTEMPTS - 1:
                delay = 3 * (2 ** attempt)

                logger.warning(
                    "MusicBrainz returned HTTP %s. "
                    "Retrying in %s seconds.",
                    status,
                    delay,
                )

                await asyncio.sleep(delay)

        except httpx.RequestError as exc:
            last_error = exc

            if attempt < MAX_ATTEMPTS - 1:
                delay = 3 * (2 ** attempt)

                logger.warning(
                    "MusicBrainz connection failed. "
                    "Retrying in %s seconds: %s",
                    delay,
                    exc,
                )

                await asyncio.sleep(delay)

    # Fall back to previously cached results if available.
    stale_data = _get_stale_cache(cached, endpoint)

    if stale_data is not None:
        return stale_data

    if last_error:
        raise last_error

    raise RuntimeError(
        "MusicBrainz request failed after retries."
    )


_load_cache()


async def search_recordings(
    query: str,
    limit: int = 10,
) -> list[dict]:

    params = {
        "query": query,
        "fmt": "json",
        "limit": min(max(limit, 1), 25),
    }

    data = await _request_json(
        "recording",
        params,
    )

    results = []

    for recording in data.get("recordings", []):
        artists = [
            item["name"]
            for item in recording.get("artist-credit", [])
            if isinstance(item, dict)
            and item.get("name")
        ]

        recording_tags = [
            tag["name"]
            for tag in recording.get("tags", [])
            if tag.get("name")
        ]

        results.append({
            "id": recording.get("id"),
            "title": recording.get("title"),
            "artists": artists,
            "length": recording.get("length"),
            "first_release_date": recording.get(
                "first-release-date"
            ),
            "recording_tags": recording_tags,
        })

    return results
async def lookup_recording_tags(recording_id: str) -> list[str]:
    data = await _request_json(
        f"recording/{recording_id}",
        {
            "fmt": "json",
            "inc": "tags",
        },
    )

    return [
        tag["name"]
        for tag in data.get("tags", [])
        if isinstance(tag, dict) and tag.get("name")
    ]

async def search_artists(
    query: str,
    limit: int = 5,
) -> list[dict]:

    params = {
        "query": query,
        "fmt": "json",
        "limit": min(max(limit, 1), 25),
    }

    data = await _request_json(
        "artist",
        params,
    )

    return [
        {
            "id": artist.get("id"),
            "name": artist.get("name"),
            "country": artist.get("country"),
            "tags": [
                tag["name"]
                for tag in artist.get("tags", [])
                if tag.get("name")
            ],
        }
        for artist in data.get("artists", [])
    ]
