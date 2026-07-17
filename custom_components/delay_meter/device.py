"""Shared DeviceInfo builder for the delay_meter integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo

from .const import DOMAIN
from .coordinator import DelayMeterConfigEntry


def build_device_info(entry: DelayMeterConfigEntry) -> DeviceInfo:
    """Build the single DeviceInfo shared by every entity of this config entry.

    Deliberately one Device per ConfigEntry, never per-Observation/Trip (ADR 0001) —
    do not add per-Observation identifiers here.
    """
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        entry_type=DeviceEntryType.SERVICE,
    )
