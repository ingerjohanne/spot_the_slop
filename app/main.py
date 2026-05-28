"""Karaoke Queue API.

A minimal FastAPI service for managing a shared karaoke queue. Designed to
run on a single device passed around the room — anyone can submit, vote, or
skip a song, and can search Spotify for tracks before queueing them.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Response

from app.models import AddSongRequest, QueueItemResponse, TrackSearchResponse
from app.queue_limits import enforce_queue_limit
from app.queue_service import AVERAGE_SONG_LENGTH_SECONDS, QueueItem, QueueService
from app.spotify_client import SpotifyClient
from app.utils.formatting import format_duration


app = FastAPI(
    title="Karaoke Queue",
    description="Single-device karaoke queue manager.",
    version="0.2.0",
)

queue_service = QueueService()
spotify_client = SpotifyClient()


@app.get("/queue", response_model=list[QueueItemResponse])
def get_queue() -> list[QueueItemResponse]:
    """Return the current queue, ordered by votes then submission order."""
    ordered = queue_service.ordered_queue()
    return [_serialize(item, position) for position, item in enumerate(ordered)]


@app.post("/queue", response_model=QueueItemResponse, status_code=201)
def add_song(request: AddSongRequest) -> QueueItemResponse:
    """Add a new song to the queue."""
    enforce_queue_limit(request.name, queue_service.all_items())
    item = queue_service.add(
        name=request.name,
        song_title=request.song_title,
        duration_seconds=request.duration_seconds,
    )
    return _serialize(item, _position_of(item))


@app.post("/queue/{song_id}/vote", response_model=QueueItemResponse)
def vote_for_song(song_id: str) -> QueueItemResponse:
    """Upvote a song in the queue."""
    item = queue_service.vote(song_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Song not found in queue.")
    return _serialize(item, _position_of(item))


@app.delete("/queue/{song_id}")
def remove_song(song_id: str) -> Response:
    """Remove a song from the queue."""
    removed = queue_service.remove(song_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Song not found in queue.")
    return Response(status_code=204)


@app.get("/search", response_model=list[TrackSearchResponse])
def search_songs(q: str) -> list[TrackSearchResponse]:
    """Search Spotify for karaoke-friendly tracks matching ``q``."""
    tracks = spotify_client.search_tracks(q)
    return [
        TrackSearchResponse(
            id=track.id,
            title=track.title,
            artist=track.artist,
            duration=format_duration(track.duration_seconds),
        )
        for track in tracks
    ]


def _position_of(item: QueueItem) -> int:
    for index, queued in enumerate(queue_service.ordered_queue()):
        if queued.id == item.id:
            return index
    return 0


def _serialize(item: QueueItem, position: int) -> QueueItemResponse:
    duration = None
    if item.duration_seconds is not None:
        duration = f"{item.duration_seconds // 60}:{item.duration_seconds % 60}"
    return QueueItemResponse(
        id=item.id,
        name=item.requested_by,
        song_title=item.song_title,
        votes=item.votes,
        estimated_wait=format_duration(position * AVERAGE_SONG_LENGTH_SECONDS),
        duration=duration,
    )
