"""Tests for Story 10: the cancelled binary sensor."""

from __future__ import annotations

from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.delay_meter.const import DOMAIN

from tests.conftest import TEST_BASE_URL

TEST_API_KEY = "dm_" + "a" * 64
OBSERVATION_ID = "3fa2b1c4-1111-4a2b-9c3d-abcdef123456"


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


def _entity_id(hass: HomeAssistant, platform: str, unique_id: str) -> str | None:
    return er.async_get(hass).async_get_entity_id(platform, DOMAIN, unique_id)


async def test_populated_fixture_creates_cancelled_binary_sensor(
    hass: HomeAssistant, mock_observations
) -> None:
    """The populated fixture's Observation (has_cancellation=false) yields an 'off' sensor."""
    mock_observations("populated")
    await _setup_entry(hass)

    entity_id = _entity_id(hass, "binary_sensor", f"{OBSERVATION_ID}_cancelled")
    assert entity_id is not None

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "off"
    assert state.attributes["device_class"] == "problem"


async def test_unique_id_does_not_collide_with_status_or_delay_sensors(
    hass: HomeAssistant, mock_observations
) -> None:
    """The binary sensor's unique_id is distinct from the status/delay sensors'."""
    mock_observations("populated")
    await _setup_entry(hass)

    cancelled_entity_id = _entity_id(hass, "binary_sensor", f"{OBSERVATION_ID}_cancelled")
    status_entity_id = _entity_id(hass, "sensor", OBSERVATION_ID)
    delay_entity_id = _entity_id(hass, "sensor", f"{OBSERVATION_ID}_delay")

    assert cancelled_entity_id not in (status_entity_id, delay_entity_id)
