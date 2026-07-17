"""Tests for DelayMeterCoordinator's polling and 429/401 handling."""

from __future__ import annotations

import pytest
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import UpdateFailed
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.delay_meter.api import DelayMeterApiClient
from custom_components.delay_meter.const import DOMAIN
from custom_components.delay_meter.coordinator import DelayMeterCoordinator

from tests.conftest import TEST_BASE_URL

TEST_API_KEY = "dm_" + "a" * 64


def _make_coordinator(hass: HomeAssistant, base_url: str = TEST_BASE_URL) -> DelayMeterCoordinator:
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_URL: base_url, CONF_API_KEY: TEST_API_KEY})
    entry.add_to_hass(hass)
    client = DelayMeterApiClient(hass, base_url, TEST_API_KEY)
    return DelayMeterCoordinator(hass, entry, client)


async def test_successful_poll_populates_coordinator_data(hass: HomeAssistant, mock_observations) -> None:
    """A successful refresh stores the parsed observations/trips as `coordinator.data`."""
    mock_observations("populated")
    coordinator = _make_coordinator(hass)

    await coordinator.async_refresh()

    assert coordinator.last_update_success is True
    assert len(coordinator.data.observations) == 1
    assert len(coordinator.data.trips) == 1


async def test_401_raises_config_entry_auth_failed(hass: HomeAssistant, mock_observations) -> None:
    """A 401 raises `ConfigEntryAuthFailed`, not a generic `UpdateFailed`."""
    mock_observations("unauthorized")
    coordinator = _make_coordinator(hass)

    with pytest.raises(ConfigEntryAuthFailed):
        await coordinator._async_update_data()


async def test_429_raises_update_failed_carrying_retry_after(
    hass: HomeAssistant, mock_observations
) -> None:
    """A 429 raises `UpdateFailed` carrying the fixture's `Retry-After` value.

    `DataUpdateCoordinator` natively reschedules the next refresh using
    `UpdateFailed.retry_after`, overriding the fixed 120s interval for that
    one retry only.
    """
    mock_observations("rate_limited", retry_after="7")
    coordinator = _make_coordinator(hass)

    with pytest.raises(UpdateFailed) as exc_info:
        await coordinator._async_update_data()

    assert exc_info.value.retry_after == 7


async def test_429_refresh_cycle_surfaces_retry_after_to_coordinator(
    hass: HomeAssistant, mock_observations
) -> None:
    """End-to-end: a full refresh cycle records the retry_after-carrying failure."""
    mock_observations("rate_limited", retry_after="7")
    coordinator = _make_coordinator(hass)

    await coordinator.async_refresh()

    assert coordinator.last_update_success is False
    assert coordinator.last_exception.retry_after == 7


async def test_500_raises_update_failed(hass: HomeAssistant, mock_observations) -> None:
    """A 500 raises the standard `UpdateFailed` (normal coordinator retry handling)."""
    mock_observations("server_error")
    coordinator = _make_coordinator(hass)

    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()


async def test_connection_failure_marks_last_update_unsuccessful(
    hass: HomeAssistant, mock_observations
) -> None:
    """A connection failure raises `UpdateFailed` and `last_update_success` becomes False.

    Depending on `mock_observations` (without registering a route) keeps `aioresponses`
    active so the unmatched URL fails fast via a mocked `ClientConnectionError`, instead
    of triggering a real (flaky) DNS lookup — matches the pattern in `test_api.py`.
    """
    coordinator = _make_coordinator(hass, base_url="http://unreachable.invalid")

    await coordinator.async_refresh()

    assert coordinator.last_update_success is False
    assert isinstance(coordinator.last_exception, UpdateFailed)
