"""Tests for the delay_meter config flow: initial setup and reauth."""

from __future__ import annotations

from homeassistant import config_entries
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.delay_meter.const import DOMAIN

from tests.conftest import TEST_BASE_URL

TEST_API_KEY = "dm_" + "a" * 64
OTHER_API_KEY = "dm_" + "b" * 64


async def _start_user_flow(hass: HomeAssistant) -> str:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    return result["flow_id"]


async def test_valid_url_and_key_creates_entry(hass: HomeAssistant, mock_observations) -> None:
    """A valid URL + API key pair creates a config entry on the first submit."""
    mock_observations("populated")
    flow_id = await _start_user_flow(hass)

    result = await hass.config_entries.flow.async_configure(
        flow_id, {CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY}
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY}


async def test_unreachable_url_shows_cannot_connect_on_url_field(
    hass: HomeAssistant, mock_observations
) -> None:
    """An unreachable host surfaces `cannot_connect` attached to the URL field.

    Depending on `mock_observations` (without registering a route) keeps `aioresponses`
    active so the unmatched URL fails fast via a mocked `ClientConnectionError`, instead
    of triggering a real (flaky) DNS lookup.
    """
    flow_id = await _start_user_flow(hass)

    result = await hass.config_entries.flow.async_configure(
        flow_id, {CONF_URL: "http://unreachable.invalid", CONF_API_KEY: TEST_API_KEY}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_URL: "cannot_connect"}


async def test_malformed_response_shows_cannot_connect_on_url_field(
    hass: HomeAssistant, mock_observations
) -> None:
    """A reachable but non-delay-meter response is treated as `cannot_connect`."""
    mock_observations("malformed")
    flow_id = await _start_user_flow(hass)

    result = await hass.config_entries.flow.async_configure(
        flow_id, {CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_URL: "cannot_connect"}


async def test_bad_key_shows_invalid_auth_on_api_key_field(
    hass: HomeAssistant, mock_observations
) -> None:
    """A revoked/bad key surfaces `invalid_auth` attached to the API-key field."""
    mock_observations("unauthorized")
    flow_id = await _start_user_flow(hass)

    result = await hass.config_entries.flow.async_configure(
        flow_id, {CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_API_KEY: "invalid_auth"}


async def test_server_error_shows_unknown_form_level_error(
    hass: HomeAssistant, mock_observations
) -> None:
    """A `500` surfaces as a form-level `unknown` error, not attached to a field."""
    mock_observations("server_error")
    flow_id = await _start_user_flow(hass)

    result = await hass.config_entries.flow.async_configure(
        flow_id, {CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "unknown"}


async def test_duplicate_base_url_is_aborted(hass: HomeAssistant, mock_observations) -> None:
    """A second entry for the same base URL is rejected as already configured."""
    MockConfigEntry(
        domain=DOMAIN,
        unique_id=TEST_BASE_URL,
        data={CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY},
    ).add_to_hass(hass)
    mock_observations("populated")
    flow_id = await _start_user_flow(hass)

    result = await hass.config_entries.flow.async_configure(
        flow_id, {CONF_URL: TEST_BASE_URL, CONF_API_KEY: OTHER_API_KEY}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_reauth_triggered_for_correct_entry(hass: HomeAssistant, mock_observations) -> None:
    """Starting reauth for a config entry opens a flow scoped to that entry's `reauth_confirm` step."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=TEST_BASE_URL,
        data={CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY},
    )
    entry.add_to_hass(hass)

    result = await entry.start_reauth_flow(hass)

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reauth_confirm"


async def test_reauth_with_valid_key_updates_entry_and_clears_flow(
    hass: HomeAssistant, mock_observations
) -> None:
    """A valid new key during reauth updates the stored key and resumes polling."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=TEST_BASE_URL,
        data={CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY},
    )
    entry.add_to_hass(hass)
    result = await entry.start_reauth_flow(hass)
    mock_observations("populated")

    result2 = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: OTHER_API_KEY}
    )

    assert result2["type"] is FlowResultType.ABORT
    assert result2["reason"] == "reauth_successful"
    assert entry.data[CONF_API_KEY] == OTHER_API_KEY


async def test_reauth_with_bad_key_shows_invalid_auth_again(
    hass: HomeAssistant, mock_observations
) -> None:
    """Submitting another bad key during reauth re-shows `invalid_auth` without exiting the flow."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=TEST_BASE_URL,
        data={CONF_URL: TEST_BASE_URL, CONF_API_KEY: TEST_API_KEY},
    )
    entry.add_to_hass(hass)
    result = await entry.start_reauth_flow(hass)
    mock_observations("unauthorized")

    result2 = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: OTHER_API_KEY}
    )

    assert result2["type"] is FlowResultType.FORM
    assert result2["step_id"] == "reauth_confirm"
    assert result2["errors"] == {CONF_API_KEY: "invalid_auth"}
    assert entry.data[CONF_API_KEY] == TEST_API_KEY
