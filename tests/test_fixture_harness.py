"""Smoke tests proving the recorded fixture harness itself works."""

from __future__ import annotations

import json

import aiohttp
import pytest

from tests.conftest import OBSERVATIONS_URL, SCENARIOS, load_fixture


@pytest.mark.parametrize("scenario", list(SCENARIOS))
async def test_scenario_loads_and_mocks_expected_response(mock_observations, scenario) -> None:
    """Each named scenario loads its fixture file and mocks the documented status/body."""
    mock_observations(scenario)
    spec = SCENARIOS[scenario]

    async with aiohttp.ClientSession() as session, session.get(OBSERVATIONS_URL) as response:
        assert response.status == spec["status"]
        body = await response.text()
        assert body == load_fixture(spec["fixture"])


async def test_rate_limited_scenario_honors_custom_retry_after(mock_observations) -> None:
    """The `retry_after` override replaces the scenario's default `Retry-After` header."""
    mock_observations("rate_limited", retry_after="42")

    async with aiohttp.ClientSession() as session, session.get(OBSERVATIONS_URL) as response:
        assert response.headers["Retry-After"] == "42"


def test_json_fixtures_are_valid_json() -> None:
    """Every fixture used as a JSON body actually parses as JSON."""
    for spec in SCENARIOS.values():
        if spec["content_type"] == "application/json":
            json.loads(load_fixture(spec["fixture"]))
