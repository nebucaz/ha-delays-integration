"""Tests for Story 8 (status sensor) and Story 9 (delay sensor)."""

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


async def test_populated_fixture_creates_status_sensor_with_state_and_attributes(
    hass: HomeAssistant, mock_observations
) -> None:
    """The populated fixture's one Observation yields one status sensor with correct data."""
    mock_observations("populated")
    await _setup_entry(hass)

    entity_id = _entity_id(hass, "sensor", OBSERVATION_ID)
    assert entity_id is not None

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "on_time"
    assert state.attributes["direction_name"] == "Bern"
    assert state.attributes["line_ref"] == "ch:1:Line:88:S8"
    assert state.attributes["aimed_departure_time"] == ""
    assert state.attributes["has_cancellation"] is False


async def test_populated_fixture_creates_delay_sensor_with_numeric_state_and_unit(
    hass: HomeAssistant, mock_observations
) -> None:
    """The populated fixture's one Observation yields one delay sensor in minutes."""
    mock_observations("populated")
    await _setup_entry(hass)

    entity_id = _entity_id(hass, "sensor", f"{OBSERVATION_ID}_delay")
    assert entity_id is not None

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "0"
    assert state.attributes["unit_of_measurement"] == "min"
    assert state.attributes["state_class"] == "measurement"


async def test_unique_id_matches_observation_id_exactly(
    hass: HomeAssistant, mock_observations
) -> None:
    """The status sensor's unique_id is the raw Observation UUID, not a derived value."""
    mock_observations("populated")
    await _setup_entry(hass)

    entity_registry = er.async_get(hass)
    entry = entity_registry.async_get(_entity_id(hass, "sensor", OBSERVATION_ID))

    assert entry.unique_id == OBSERVATION_ID


async def test_delay_sensor_unique_id_does_not_collide_with_status_sensor(
    hass: HomeAssistant, mock_observations
) -> None:
    """Status and delay sensors for the same Observation have distinct unique_ids."""
    mock_observations("populated")
    await _setup_entry(hass)

    status_entity_id = _entity_id(hass, "sensor", OBSERVATION_ID)
    delay_entity_id = _entity_id(hass, "sensor", f"{OBSERVATION_ID}_delay")

    assert status_entity_id != delay_entity_id


async def test_empty_fixture_creates_no_sensors(hass: HomeAssistant, mock_observations) -> None:
    """An empty-account fixture produces zero status/delay sensors, no error."""
    mock_observations("empty")

    entry = await _setup_entry(hass)

    entity_registry = er.async_get(hass)
    sensor_entities = [
        entity
        for entity in entity_registry.entities.values()
        if entity.config_entry_id == entry.entry_id and entity.domain == "sensor"
    ]
    assert sensor_entities == []


async def test_new_observation_on_later_poll_adds_entities_without_restart(
    hass: HomeAssistant, mock_observations
) -> None:
    """An Observation appearing only after the initial refresh still gets its entities."""
    mock_observations("empty")
    entry = await _setup_entry(hass)

    assert _entity_id(hass, "sensor", OBSERVATION_ID) is None

    mock_observations("populated")
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()

    assert _entity_id(hass, "sensor", OBSERVATION_ID) is not None
    assert _entity_id(hass, "sensor", f"{OBSERVATION_ID}_delay") is not None
