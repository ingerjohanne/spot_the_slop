"""In-memory queue service.

Stores the karaoke queue in process memory. Suitable for a single-device
deployment where simplicity beats persistence — when the iPad sleeps, the
party's over anyway.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass


AVERAGE_SONG_LENGTH_SECONDS = 210
"""Rough average track length used to estimate how long until a song plays."""


@dataclass
class QueueItem:
    """A single queued song."""

    id: str
    requested_by: str
    song_title: str
    submitted_at: int
    votes: int = 0
    duration_seconds: int | None = None


class QueueService:
    """In-memory karaoke queue keyed by song id."""

    def __init__(self) -> None:
        self._items: dict[str, QueueItem] = {}
        self._submission_counter = itertools.count()
        self._id_counter = itertools.count(1)

    def add(
        self,
        *,
        name: str,
        song_title: str,
        duration_seconds: int | None = None,
    ) -> QueueItem:
        """Add a new song to the queue and return the stored item."""
        item = QueueItem(
            id=self._next_id(),
            requested_by=name,
            song_title=song_title,
            submitted_at=next(self._submission_counter),
            duration_seconds=duration_seconds,
        )
        self._items[item.id] = item
        return item

    def vote(self, song_id: str) -> QueueItem | None:
        """Increment a song's vote count, or return ``None`` if not found."""
        item = self._items.get(song_id)
        if item is None:
            return None
        item.votes += 1
        return item

    def remove(self, song_id: str) -> bool:
        """Remove a song from the queue. Returns whether anything was removed."""
        return self._items.pop(song_id, None) is not None

    def ordered_queue(self) -> list[QueueItem]:
        """Return the queue sorted by votes (desc), then submission order (asc)."""
        return sorted(
            self._items.values(),
            key=lambda item: (-item.votes, item.submitted_at),
        )

    def all_items(self) -> list[QueueItem]:
        """Return every queued item in arbitrary order."""
        return list(self._items.values())

    def clear(self) -> None:
        """Reset the queue. Primarily useful in tests."""
        self._items.clear()

    def _next_id(self) -> str:
        return f"song-{next(self._id_counter):04d}"
