"""Config flow for the delay_meter integration."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_API_KEY, CONF_URL

from .api import DelayMeterApiClient
from .const import DOMAIN
from .exceptions import DelayMeterAuthError, DelayMeterConnectionError, DelayMeterUnknownError

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL): str,
        vol.Required(CONF_API_KEY): str,
    }
)

STEP_REAUTH_DATA_SCHEMA = vol.Schema({vol.Required(CONF_API_KEY): str})


class DelayMeterConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for delay_meter."""

    VERSION = 1

    async def _async_validate(self, base_url: str, api_key: str) -> dict[str, str]:
        """Validate a base URL/API key pair with one live call. Returns an errors dict."""
        client = DelayMeterApiClient(self.hass, base_url, api_key)
        try:
            await client.async_get_observations()
        except DelayMeterAuthError:
            return {CONF_API_KEY: "invalid_auth"}
        except DelayMeterConnectionError:
            return {CONF_URL: "cannot_connect"}
        except DelayMeterUnknownError:
            return {"base": "unknown"}
        return {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Handle the initial step: base URL + API key, validated together."""
        errors: dict[str, str] = {}
        if user_input is not None:
            base_url = user_input[CONF_URL].rstrip("/")
            errors = await self._async_validate(base_url, user_input[CONF_API_KEY])
            if not errors:
                await self.async_set_unique_id(base_url)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=base_url,
                    data={CONF_URL: base_url, CONF_API_KEY: user_input[CONF_API_KEY]},
                )

        return self.async_show_form(step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors)

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        """Handle reauth triggered by the coordinator's `ConfigEntryAuthFailed`."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Prompt for a replacement API key; the base URL is unchanged."""
        errors: dict[str, str] = {}
        reauth_entry = self._get_reauth_entry()
        if user_input is not None:
            base_url = reauth_entry.data[CONF_URL]
            errors = await self._async_validate(base_url, user_input[CONF_API_KEY])
            if not errors:
                return self.async_update_reload_and_abort(
                    reauth_entry,
                    data_updates={CONF_API_KEY: user_input[CONF_API_KEY]},
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=STEP_REAUTH_DATA_SCHEMA,
            errors=errors,
        )
