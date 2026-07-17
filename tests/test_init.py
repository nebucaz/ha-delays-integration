"""Tests wiring the coordinator into `async_setup_entry`, and the 401-to-reauth path."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.delay_meter.const import DOMAIN
from custom_components.delay_meter.coordinator import DelayMeterCoordinator

from tests.conftest import TEST_BASE_URL

TEST_API_KEY = "dm_" + "a" * 64


async def _setup_entry(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=TEST_BASE_URL,
        data={CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY},
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_setup_entry_creates_coordinator_and_polls_once(
    hass: HomeAssistant, mock_observations
) -> None:
    """Setup wires one coordinator per config entry and completes its first refresh."""
    mock_observations("populated")

    entry = await _setup_entry(hass)

    assert entry.state is ConfigEntryState.LOADED
    assert isinstance(entry.runtime_data, DelayMeterCoordinator)
    assert entry.runtime_data.last_update_success is True
    assert len(entry.runtime_data.data.observations) == 1


async def test_setup_entry_with_401_triggers_reauth_for_this_entry(
    hass: HomeAssistant, mock_observations
) -> None:
    """A 401 on first refresh fails setup and starts a reauth flow scoped to this entry."""
    mock_observations("unauthorized")

    entry = await _setup_entry(hass)

    assert entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert any(
        flow["context"]["source"] == "reauth" and flow["context"]["entry_id"] == entry.entry_id
        for flow in flows
    )
