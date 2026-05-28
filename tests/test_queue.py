"""Tests for the queue API."""

from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.queue_limits import MAX_SONGS_PER_USER
from app.spotify_client import TrackResult


def test_empty_queue_returns_empty_list(client: TestClient) -> None:
    response = client.get("/queue")
    assert response.status_code == 200
    assert response.json() == []


def test_add_song_returns_queued_item(client: TestClient) -> None:
    response = client.post(
        "/queue",
        json={"name": "Alice", "song_title": "Bohemian Rhapsody"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Alice"
    assert body["song_title"] == "Bohemian Rhapsody"
    assert body["votes"] == 0
    assert body["estimated_wait"] == "0:00"


def test_queue_orders_by_votes_then_submission_order(client: TestClient) -> None:
    first = client.post("/queue", json={"name": "Alice", "song_title": "Song A"}).json()
    second = client.post("/queue", json={"name": "Bob", "song_title": "Song B"}).json()
    third = client.post("/queue", json={"name": "Carol", "song_title": "Song C"}).json()

    client.post(f"/queue/{second['id']}/vote")
    client.post(f"/queue/{second['id']}/vote")
    client.post(f"/queue/{third['id']}/vote")

    queue = client.get("/queue").json()
    assert [item["id"] for item in queue] == [second["id"], third["id"], first["id"]]


def test_vote_increments_vote_count(client: TestClient) -> None:
    created = client.post(
        "/queue", json={"name": "Alice", "song_title": "Wonderwall"}
    ).json()

    response = client.post(f"/queue/{created['id']}/vote")
    assert response.status_code == 200
    assert response.json()["votes"] == 1


def test_vote_on_missing_song_returns_404(client: TestClient) -> None:
    response = client.post("/queue/song-9999/vote")
    assert response.status_code == 404


def test_remove_song_deletes_from_queue(client: TestClient) -> None:
    created = client.post(
        "/queue", json={"name": "Alice", "song_title": "Wonderwall"}
    ).json()

    response = client.delete(f"/queue/{created['id']}")
    assert response.status_code == 204
    assert client.get("/queue").json() == []


def test_remove_missing_song_returns_404(client: TestClient) -> None:
    response = client.delete("/queue/song-9999")
    assert response.status_code == 404


def test_estimated_wait_uses_position_in_queue(client: TestClient) -> None:
    client.post("/queue", json={"name": "Alice", "song_title": "Song A"})
    client.post("/queue", json={"name": "Bob", "song_title": "Song B"})
    client.post("/queue", json={"name": "Carol", "song_title": "Song C"})

    queue = client.get("/queue").json()
    assert queue[0]["estimated_wait"] == "0:00"
    assert queue[1]["estimated_wait"] == "3:30"
    assert queue[2]["estimated_wait"] == "7:00"


def test_add_song_with_duration_returns_formatted_duration(client: TestClient) -> None:
    response = client.post(
        "/queue",
        json={
            "name": "Alice",
            "song_title": "Bohemian Rhapsody",
            "duration_seconds": 354,
        },
    )

    assert response.status_code == 201
    assert response.json()["duration"] == "5:54"


def test_queue_limit_rejects_after_three_songs(client: TestClient) -> None:
    for index in range(MAX_SONGS_PER_USER):
        response = client.post(
            "/queue",
            json={"name": "Alice", "song_title": f"Song {index}"},
        )
        assert response.status_code == 201

    response = client.post(
        "/queue",
        json={"name": "Alice", "song_title": "One Too Many"},
    )
    assert response.status_code == 429


@pytest.fixture()
def patched_spotify(monkeypatch: pytest.MonkeyPatch):
    """Stub out the route-level Spotify client with deterministic results."""

    def _install(results: list[TrackResult]) -> None:
        def fake_search_tracks(self, query, **_kwargs):
            return list(results)

        monkeypatch.setattr(
            "app.spotify_client.SpotifyClient.search_tracks",
            fake_search_tracks,
        )

    return _install


def test_search_returns_formatted_tracks(
    client: TestClient, patched_spotify: Any
) -> None:
    patched_spotify(
        [
            TrackResult(
                id="track-1",
                title="Don't Stop Believin'",
                artist="Journey",
                duration_seconds=251,
            ),
            TrackResult(
                id="track-2",
                title="Mr. Brightside",
                artist="The Killers",
                duration_seconds=222,
            ),
        ]
    )

    response = client.get("/search", params={"q": "anthem"})
    assert response.status_code == 200
    assert response.json() == [
        {
            "id": "track-1",
            "title": "Don't Stop Believin'",
            "artist": "Journey",
            "duration": "4:11",
        },
        {
            "id": "track-2",
            "title": "Mr. Brightside",
            "artist": "The Killers",
            "duration": "3:42",
        },
    ]
