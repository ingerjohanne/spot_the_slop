"""Shared pytest fixtures."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app, queue_service


@pytest.fixture()
def client() -> TestClient:
    """Provide a TestClient with a freshly cleared queue."""
    queue_service.clear()
    return TestClient(app)
