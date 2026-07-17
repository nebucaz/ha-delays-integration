"""Diagnostics support for the delay_meter integration."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant

from .coordinator import DelayMeterConfigEntry

TO_REDACT = {CONF_API_KEY}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: DelayMeterConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry: entry data (API key redacted) plus coordinator data."""
    coordinator = entry.runtime_data
    data = coordinator.data

    return {
        "entry_data": async_redact_data(dict(entry.data), TO_REDACT),
        "coordinator": {
            "last_update_success": coordinator.last_update_success,
            "data": {
                "observations": [asdict(observation) for observation in data.observations],
                "trips": data.trips,
            }
            if data is not None
            else None,
        },
    }
