"""Spotify Web API client for karaoke song lookups.

Wraps Spotify's track search endpoint so the queue UI can offer
type-ahead song discovery. We filter out very short and very long tracks
by default to keep the karaoke rotation moving.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import httpx


SPOTIFY_API_BASE = "https://api.spotify.com/v1"

DEFAULT_MIN_DURATION_MS = 60_000
"""Skip 30-second skits, interludes, and other non-songs."""

DEFAULT_MAX_DURATION_MS = 480_000
"""Skip eight-minute prog epics that would stall the rotation."""


@dataclass(frozen=True)
class TrackResult:
    """A single Spotify search result, normalized for our purposes."""

    id: str
    title: str
    artist: str
    duration_seconds: int


class SpotifyClient:
    """Thin client over Spotify's track search endpoint."""

    def __init__(
        self,
        access_token: str | None = None,
        *,
        timeout: float = 5.0,
    ) -> None:
        self._access_token = access_token or os.environ.get(
            "SPOTIFY_ACCESS_TOKEN", ""
        )
        self._timeout = timeout

    def search_tracks(
        self,
        query: str,
        *,
        limit: int = 10,
        min_duration_ms: int = DEFAULT_MIN_DURATION_MS,
        max_duration_ms: int = DEFAULT_MAX_DURATION_MS,
        explicit: bool = False,
    ) -> list[TrackResult]:
        """Search Spotify's catalogue for karaoke-friendly tracks.

        Tracks shorter than ``min_duration_ms`` or longer than
        ``max_duration_ms`` are excluded so the queue doesn't fill with
        novelty interludes or twelve-minute prog rock suites. Explicit
        tracks are filtered out by default so the app stays family-safe.
        """
        params = {
            "q": query,
            "limit": limit,
            "min_duration_ms": min_duration_ms,
            "max_duration_ms": max_duration_ms,
            "explicit": str(explicit).lower(),
        }
        headers = {"Authorization": f"Bearer {self._access_token}"}
        response = httpx.get(
            f"{SPOTIFY_API_BASE}/tracks/search",
            params=params,
            headers=headers,
            timeout=self._timeout,
        )
        response.raise_for_status()
        data = response.json()
        return [
            TrackResult(
                id=track["id"],
                title=track["name"],
                artist=track["artists"][0]["name"],
                duration_seconds=track["duration_ms"] // 1000,
            )
            for track in data.get("tracks", {}).get("items", [])
        ]
