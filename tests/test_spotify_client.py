"""Tests for the Spotify client."""

from __future__ import annotations

from typing import Any

import pytest

from app.spotify_client import SpotifyClient, TrackResult


class _FakeResponse:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, Any]:
        return self._payload


@pytest.fixture()
def captured_request() -> dict[str, Any]:
    return {}


@pytest.fixture()
def fake_spotify(monkeypatch: pytest.MonkeyPatch, captured_request: dict[str, Any]):
    """Replace ``httpx.get`` with a stub that returns canned Spotify-shaped data."""

    def _install(payload: dict[str, Any]) -> None:
        def fake_get(url, params, headers, timeout):
            captured_request["url"] = url
            captured_request["params"] = params
            captured_request["headers"] = headers
            return _FakeResponse(payload)

        monkeypatch.setattr("app.spotify_client.httpx.get", fake_get)

    return _install


def test_search_tracks_returns_normalized_results(fake_spotify, captured_request):
    fake_spotify(
        {
            "tracks": {
                "items": [
                    {
                        "id": "track-abc",
                        "name": "Bohemian Rhapsody",
                        "artists": [{"name": "Queen"}],
                        "duration_ms": 354_000,
                    },
                    {
                        "id": "track-def",
                        "name": "Don't Stop Me Now",
                        "artists": [{"name": "Queen"}],
                        "duration_ms": 209_000,
                    },
                ]
            }
        }
    )

    client = SpotifyClient(access_token="test-token")
    results = client.search_tracks("Queen")

    assert results == [
        TrackResult(
            id="track-abc",
            title="Bohemian Rhapsody",
            artist="Queen",
            duration_seconds=354,
        ),
        TrackResult(
            id="track-def",
            title="Don't Stop Me Now",
            artist="Queen",
            duration_seconds=209,
        ),
    ]
    assert captured_request["params"]["q"] == "Queen"
    assert captured_request["headers"]["Authorization"] == "Bearer test-token"


def test_search_tracks_returns_empty_list_when_no_matches(fake_spotify):
    fake_spotify({"tracks": {"items": []}})

    client = SpotifyClient(access_token="test-token")
    results = client.search_tracks("not-a-real-song")

    assert results == []
