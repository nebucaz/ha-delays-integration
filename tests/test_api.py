"""Tests for DelayMeterApiClient's parsing and exception taxonomy."""

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant

from custom_components.delay_meter.api import DelayMeterApiClient
from custom_components.delay_meter.exceptions import (
    DelayMeterAuthError,
    DelayMeterConnectionError,
    DelayMeterRateLimitError,
    DelayMeterUnknownError,
)

from tests.conftest import TEST_BASE_URL

TEST_API_KEY = "dm_" + "a" * 64


def _make_client(hass: HomeAssistant) -> DelayMeterApiClient:
    return DelayMeterApiClient(hass, TEST_BASE_URL, TEST_API_KEY)


async def test_populated_response_parses_all_observation_fields(hass: HomeAssistant, mock_observations) -> None:
    """A 200 with real data parses every documented Observation field."""
    mock_observations("populated")
    client = _make_client(hass)

    result = await client.async_get_observations()

    assert len(result.observations) == 1
    observation = result.observations[0]
    assert observation.id == "3fa2b1c4-1111-4a2b-9c3d-abcdef123456"
    assert observation.name == "S8 to Bern"
    assert observation.type == "line"
    assert observation.status == "on_time"
    assert observation.delay_minutes == 0
    assert observation.has_cancellation is False
    assert observation.aimed_departure_time == ""
    assert observation.created_at == "2026-07-15T10:00:00Z"
    assert observation.line_ref == "ch:1:Line:88:S8"
    assert observation.origin_stop_ref == "ch:1:sloid:8058"
    assert observation.stop_point_ref == "ch:1:sloid:8050"
    assert observation.direction_name == "Bern"
    assert len(result.trips) == 1


async def test_empty_account_response_parses_to_empty_lists(hass: HomeAssistant, mock_observations) -> None:
    """The documented empty-account shape parses without error, no null-guards needed."""
    mock_observations("empty")
    client = _make_client(hass)

    result = await client.async_get_observations()

    assert result.observations == []
    assert result.trips == []


async def test_401_raises_auth_error(hass: HomeAssistant, mock_observations) -> None:
    mock_observations("unauthorized")
    client = _make_client(hass)

    with pytest.raises(DelayMeterAuthError):
        await client.async_get_observations()


async def test_429_raises_rate_limit_error_with_parsed_retry_after(hass: HomeAssistant, mock_observations) -> None:
    mock_observations("rate_limited", retry_after="7")
    client = _make_client(hass)

    with pytest.raises(DelayMeterRateLimitError) as exc_info:
        await client.async_get_observations()

    assert exc_info.value.retry_after == 7


async def test_500_raises_unknown_error(hass: HomeAssistant, mock_observations) -> None:
    mock_observations("server_error")
    client = _make_client(hass)

    with pytest.raises(DelayMeterUnknownError):
        await client.async_get_observations()


async def test_malformed_response_raises_connection_error(hass: HomeAssistant, mock_observations) -> None:
    """A non-JSON body (e.g. an HTML error page) is treated as a connection failure."""
    mock_observations("malformed")
    client = _make_client(hass)

    with pytest.raises(DelayMeterConnectionError):
        await client.async_get_observations()


async def test_connection_failure_raises_connection_error(hass: HomeAssistant, mock_observations) -> None:
    """A network-level failure (no mock registered) surfaces as DelayMeterConnectionError."""
    client = DelayMeterApiClient(hass, "http://unreachable.invalid", TEST_API_KEY)

    with pytest.raises(DelayMeterConnectionError):
        await client.async_get_observations()


async def test_api_key_never_appears_in_exception_or_repr(hass: HomeAssistant, mock_observations) -> None:
    """The raw API key must never leak into an exception message or the client's repr."""
    mock_observations("unauthorized")
    client = _make_client(hass)

    with pytest.raises(DelayMeterAuthError) as exc_info:
        await client.async_get_observations()

    assert TEST_API_KEY not in str(exc_info.value)
    assert TEST_API_KEY not in repr(client)
    assert TEST_API_KEY not in str(client)
