"""Pydantic request and response models for the queue API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AddSongRequest(BaseModel):
    """Payload for ``POST /queue``."""

    name: str = Field(
        ...,
        min_length=1,
        max_length=40,
        description="Display name of the singer.",
    )
    song_title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Title of the song to queue.",
    )
    duration_seconds: int | None = Field(
        default=None,
        ge=0,
        description="Track length in seconds, typically supplied from Spotify search.",
    )


class QueueItemResponse(BaseModel):
    """Public representation of a single queued song."""

    id: str
    name: str
    song_title: str
    votes: int
    estimated_wait: str = Field(
        ...,
        description="Estimated time until this song starts, formatted as M:SS.",
    )
    duration: str | None = Field(
        default=None,
        description="Track length formatted as M:SS, when known.",
    )


class TrackSearchResponse(BaseModel):
    """A single search result returned by ``GET /search``."""

    id: str
    title: str
    artist: str
    duration: str
