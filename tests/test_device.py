"""Tests for Story 7: one Device per ConfigEntry (ADR 0001)."""

from __future__ import annotations

from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.delay_meter.const import DOMAIN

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


async def test_setup_registers_exactly_one_device(hass: HomeAssistant, mock_observations) -> None:
    """After setup with N Observations, exactly one device exists for the config entry."""
    mock_observations("populated")

    entry = await _setup_entry(hass)

    device_registry = dr.async_get(hass)
    devices = dr.async_entries_for_config_entry(device_registry, entry.entry_id)

    assert len(devices) == 1
    assert devices[0].identifiers == {(DOMAIN, entry.entry_id)}
    assert devices[0].name == entry.title
