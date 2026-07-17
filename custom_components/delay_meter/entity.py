"""Shared entity base class for Observation-scoped entities."""

from __future__ import annotations

from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import DelayMeterConfigEntry, DelayMeterCoordinator
from .device import build_device_info
from .models import Observation


class DelayMeterObservationEntity(CoordinatorEntity[DelayMeterCoordinator]):
    """Base for entities tracking one Observation by id across coordinator refreshes."""

    _attr_has_entity_name = False

    def __init__(
        self,
        coordinator: DelayMeterCoordinator,
        entry: DelayMeterConfigEntry,
        observation_id: str,
    ) -> None:
        super().__init__(coordinator)
        self._observation_id = observation_id
        self._attr_device_info = build_device_info(entry)

    @property
    def _observation(self) -> Observation | None:
        """Look up this entity's current Observation, or None if it dropped off the API."""
        for observation in self.coordinator.data.observations:
            if observation.id == self._observation_id:
                return observation
        return None

    @property
    def available(self) -> bool:
        """Unavailable if the coordinator failed, or this Observation disappeared."""
        return super().available and self._observation is not None
