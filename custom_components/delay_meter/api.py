"""Async client for delay-meter's Public API."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .exceptions import (
    DelayMeterAuthError,
    DelayMeterConnectionError,
    DelayMeterRateLimitError,
    DelayMeterUnknownError,
)
from .models import Observation

OBSERVATIONS_PATH = "/api/v1/observations"


@dataclass(slots=True, frozen=True)
class ObservationsResponse:
    """Parsed response from `GET /api/v1/observations`."""

    observations: list[Observation]
    trips: list[dict[str, Any]]


class DelayMeterApiClient:
    """Wraps `GET /api/v1/observations` with typed parsing and error handling."""

    def __init__(self, hass: HomeAssistant, base_url: str, api_key: str) -> None:
        self._session = async_get_clientsession(hass)
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key

    async def async_get_observations(self) -> ObservationsResponse:
        """Fetch all observations and trips owned by the authenticated account."""
        url = f"{self._base_url}{OBSERVATIONS_PATH}"
        headers = {"Authorization": f"Bearer {self._api_key}"}

        try:
            async with self._session.get(url, headers=headers) as response:
                if response.status == 401:
                    raise DelayMeterAuthError("Unauthorized")
                if response.status == 429:
                    retry_after = _parse_retry_after(response.headers.get("Retry-After"))
                    raise DelayMeterRateLimitError(retry_after)
                if response.status != 200:
                    raise DelayMeterUnknownError(f"Unexpected status {response.status}")
                try:
                    payload = await response.json(content_type=None)
                except (aiohttp.ContentTypeError, ValueError) as err:
                    raise DelayMeterConnectionError("Malformed response body") from err
        except aiohttp.ClientError as err:
            raise DelayMeterConnectionError("Connection failed") from err
        except TimeoutError as err:
            raise DelayMeterConnectionError("Request timed out") from err

        return _parse_observations_response(payload)


def _parse_retry_after(value: str | None) -> int:
    """Parse the `Retry-After` header as plain integer seconds."""
    if value is None:
        return 0
    try:
        return int(value)
    except ValueError:
        return 0


def _parse_observations_response(payload: Any) -> ObservationsResponse:
    """Parse the `{"observations": [...], "trips": [...]}` envelope."""
    try:
        observations = [Observation.from_dict(item) for item in payload["observations"]]
        trips = list(payload["trips"])
    except (KeyError, TypeError) as err:
        raise DelayMeterConnectionError("Unexpected response schema") from err
    return ObservationsResponse(observations=observations, trips=trips)
