"""The delay_meter integration."""

from __future__ import annotations

from homeassistant.const import CONF_API_KEY, CONF_URL, Platform
from homeassistant.core import HomeAssistant

from .api import DelayMeterApiClient
from .coordinator import DelayMeterConfigEntry, DelayMeterCoordinator

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: DelayMeterConfigEntry) -> bool:
    """Set up delay_meter from a config entry."""
    client = DelayMeterApiClient(hass, entry.data[CONF_URL], entry.data[CONF_API_KEY])
    coordinator = DelayMeterCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: DelayMeterConfigEntry) -> bool:
    """Unload a delay_meter config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
