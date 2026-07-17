"""Status and delay sensors, one pair per Observation."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import STATUS_OPTIONS
from .coordinator import DelayMeterConfigEntry
from .entity import DelayMeterObservationEntity

DELAY_UNIT_MINUTES = "min"


class DelayMeterStatusSensor(DelayMeterObservationEntity, SensorEntity):
    """Enum sensor reporting an Observation's current delay status."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATUS_OPTIONS
    _attr_translation_key = "status"

    def __init__(
        self, coordinator, entry: DelayMeterConfigEntry, observation_id: str, name: str
    ) -> None:
        super().__init__(coordinator, entry, observation_id)
        self._attr_unique_id = observation_id
        self._attr_name = f"{name} Status"

    @property
    def native_value(self) -> str | None:
        observation = self._observation
        return observation.status if observation else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        observation = self._observation
        if observation is None:
            return None
        return {
            "aimed_departure_time": observation.aimed_departure_time,
            "direction_name": observation.direction_name,
            # line_ref is non-stable and provided for cross-reference only (kickstart §4).
            "line_ref": observation.line_ref,
            "has_cancellation": observation.has_cancellation,
        }


class DelayMeterDelaySensor(DelayMeterObservationEntity, SensorEntity):
    """Numeric sensor reporting an Observation's delay in minutes."""

    _attr_native_unit_of_measurement = DELAY_UNIT_MINUTES
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self, coordinator, entry: DelayMeterConfigEntry, observation_id: str, name: str
    ) -> None:
        super().__init__(coordinator, entry, observation_id)
        self._attr_unique_id = f"{observation_id}_delay"
        self._attr_name = f"{name} Delay"

    @property
    def native_value(self) -> float | None:
        observation = self._observation
        return observation.delay_minutes if observation else None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: DelayMeterConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up status and delay sensors, adding new ones dynamically on later polls."""
    coordinator = entry.runtime_data
    known_ids: set[str] = set()

    @callback
    def _async_add_new_entities() -> None:
        new_observations = [
            observation
            for observation in coordinator.data.observations
            if observation.id not in known_ids
        ]
        if not new_observations:
            return
        entities: list[SensorEntity] = []
        for observation in new_observations:
            known_ids.add(observation.id)
            entities.append(
                DelayMeterStatusSensor(coordinator, entry, observation.id, observation.name)
            )
            entities.append(
                DelayMeterDelaySensor(coordinator, entry, observation.id, observation.name)
            )
        async_add_entities(entities)

    entry.async_on_unload(coordinator.async_add_listener(_async_add_new_entities))
    _async_add_new_entities()
