"""Shared fixtures for delay_meter tests: recorded response scenarios over mocked HTTP."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from aioresponses import aioresponses

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Make `custom_components/delay_meter` discoverable by HA's loader in every test."""

TEST_BASE_URL = "http://delay-meter.example.com"
OBSERVATIONS_URL = f"{TEST_BASE_URL}/api/v1/observations"

# One entry per documented `GET /api/v1/observations` outcome (kickstart §4, §5).
SCENARIOS: dict[str, dict[str, Any]] = {
    "populated": {
        "status": 200,
        "fixture": "observations_populated.json",
        "content_type": "application/json",
    },
    "empty": {
        "status": 200,
        "fixture": "observations_empty.json",
        "content_type": "application/json",
    },
    "unauthorized": {
        "status": 401,
        "fixture": "error_401.json",
        "content_type": "application/json",
    },
    "rate_limited": {
        "status": 429,
        "fixture": "error_429.json",
        "content_type": "application/json",
        "headers": {"Retry-After": "7"},
    },
    "server_error": {
        "status": 500,
        "fixture": "error_500.json",
        "content_type": "application/json",
    },
    "malformed": {
        "status": 200,
        "fixture": "malformed_response.html",
        "content_type": "text/html",
    },
}


def load_fixture(filename: str) -> str:
    """Read a raw fixture file's contents as text."""
    return (FIXTURES_DIR / filename).read_text()


@pytest.fixture
def mock_observations() -> Any:
    """Yield a function that registers one named scenario against the mocked HTTP layer.

    Usage: `mock_observations("rate_limited", retry_after="3")`.
    """
    # Passthrough for the loopback address lets `hass_client`-driven requests (e.g.
    # diagnostics tests hitting HA's own local test server) reach it for real,
    # while the delay-meter API origin below stays fully mocked.
    with aioresponses(passthrough=["http://127.0.0.1"]) as mocked:

        def _register(scenario: str, *, retry_after: str | None = None) -> None:
            spec = SCENARIOS[scenario]
            headers = dict(spec.get("headers", {}))
            if retry_after is not None:
                headers["Retry-After"] = retry_after
            mocked.get(
                OBSERVATIONS_URL,
                status=spec["status"],
                body=load_fixture(spec["fixture"]),
                content_type=spec["content_type"],
                headers=headers,
            )

        yield _register
