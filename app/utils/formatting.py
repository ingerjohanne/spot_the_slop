"""Display formatting helpers."""

from __future__ import annotations


def format_duration(seconds: int) -> str:
    """Format a non-negative duration in seconds as ``M:SS``.

    Examples:
        >>> format_duration(185)
        '3:05'
        >>> format_duration(60)
        '1:00'
        >>> format_duration(7)
        '0:07'
    """
    if seconds < 0:
        raise ValueError("Duration must be non-negative.")
    minutes, remainder = divmod(seconds, 60)
    return f"{minutes}:{remainder:02d}"
