"""DataUpdateCoordinator for the delay_meter integration."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DelayMeterApiClient, ObservationsResponse
from .const import DOMAIN, POLL_INTERVAL_SECONDS
from .exceptions import (
    DelayMeterAuthError,
    DelayMeterConnectionError,
    DelayMeterRateLimitError,
    DelayMeterUnknownError,
)

_LOGGER = logging.getLogger(__name__)

type DelayMeterConfigEntry = ConfigEntry[DelayMeterCoordinator]


class DelayMeterCoordinator(DataUpdateCoordinator[ObservationsResponse]):
    """Polls `GET /api/v1/observations` on a fixed interval."""

    config_entry: DelayMeterConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: DelayMeterConfigEntry,
        client: DelayMeterApiClient,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=POLL_INTERVAL_SECONDS),
        )
        self._client = client

    async def _async_update_data(self) -> ObservationsResponse:
        """Fetch the latest observations, translating client errors to coordinator semantics."""
        try:
            return await self._client.async_get_observations()
        except DelayMeterAuthError as err:
            raise ConfigEntryAuthFailed("Invalid or revoked API key") from err
        except DelayMeterRateLimitError as err:
            raise UpdateFailed(str(err), retry_after=err.retry_after) from err
        except (DelayMeterConnectionError, DelayMeterUnknownError) as err:
            raise UpdateFailed(str(err)) from err
