"""Tests for ``app.utils.formatting``."""

from __future__ import annotations

import pytest

from app.utils.formatting import format_duration


def test_format_duration_zero_seconds() -> None:
    assert format_duration(0) == "0:00"


def test_format_duration_under_a_minute() -> None:
    assert format_duration(7) == "0:07"


def test_format_duration_zero_pads_seconds() -> None:
    assert format_duration(185) == "3:05"


def test_format_duration_exact_minute() -> None:
    assert format_duration(60) == "1:00"


def test_format_duration_rejects_negative() -> None:
    with pytest.raises(ValueError):
        format_duration(-1)
