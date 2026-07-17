"""Cancelled binary sensor, one per Observation."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import DelayMeterConfigEntry
from .entity import DelayMeterObservationEntity


class DelayMeterCancelledBinarySensor(DelayMeterObservationEntity, BinarySensorEntity):
    """Binary sensor that is on when an Observation has a cancellation."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(
        self, coordinator, entry: DelayMeterConfigEntry, observation_id: str, name: str
    ) -> None:
        super().__init__(coordinator, entry, observation_id)
        self._attr_unique_id = f"{observation_id}_cancelled"
        self._attr_name = f"{name} Cancelled"

    @property
    def is_on(self) -> bool | None:
        observation = self._observation
        return observation.has_cancellation if observation else None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: DelayMeterConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up cancelled binary sensors, adding new ones dynamically on later polls."""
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
        entities = []
        for observation in new_observations:
            known_ids.add(observation.id)
            entities.append(
                DelayMeterCancelledBinarySensor(coordinator, entry, observation.id, observation.name)
            )
        async_add_entities(entities)

    entry.async_on_unload(coordinator.async_add_listener(_async_add_new_entities))
    _async_add_new_entities()
