"""Per-user submission limits for the karaoke queue.

Keeps the rotation fair by capping each singer at a small number of active
songs. The host account is exempt so they can keep the show moving when
needed.
"""

from __future__ import annotations

from fastapi import HTTPException

from app.queue_service import QueueItem


MAX_SONGS_PER_USER = 3
"""How many songs a single singer is allowed to have in the queue at once."""


def enforce_queue_limit(name: str, queue: list[QueueItem]) -> None:
    """Raise an HTTP 429 if ``name`` already has the maximum songs queued."""
    if name.lower() == "host":
        return
    user_count = sum(
        1 for item in queue if item.requested_by.lower() == name.lower()
    )
    if user_count >= MAX_SONGS_PER_USER:
        raise HTTPException(
            status_code=429,
            detail=(
                f"You've already queued {MAX_SONGS_PER_USER} songs. "
                "Let others sing!"
            ),
        )
