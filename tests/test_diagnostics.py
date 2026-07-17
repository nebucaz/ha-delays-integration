"""Tests for Story 11: diagnostics with API-key redaction."""

from __future__ import annotations

import json

from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.diagnostics import (
    get_diagnostics_for_config_entry,
)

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


async def test_diagnostics_redacts_api_key(
    hass: HomeAssistant, hass_client, mock_observations
) -> None:
    """The API key never appears in plaintext anywhere in the diagnostics payload."""
    mock_observations("populated")
    entry = await _setup_entry(hass)

    diagnostics = await get_diagnostics_for_config_entry(hass, hass_client, entry)

    assert TEST_API_KEY not in json.dumps(diagnostics)
    assert diagnostics["entry_data"][CONF_API_KEY] == "**REDACTED**"


async def test_diagnostics_includes_base_url_and_coordinator_data(
    hass: HomeAssistant, hass_client, mock_observations
) -> None:
    """Diagnostics still surface the base URL and current coordinator data for debugging."""
    mock_observations("populated")
    entry = await _setup_entry(hass)

    diagnostics = await get_diagnostics_for_config_entry(hass, hass_client, entry)

    assert diagnostics["entry_data"][CONF_URL] == TEST_BASE_URL
    assert diagnostics["coordinator"]["last_update_success"] is True
    assert len(diagnostics["coordinator"]["data"]["observations"]) == 1
