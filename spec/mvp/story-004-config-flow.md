---
<!-- Story Template — copy from here -->
---

## Story 4: Config Flow (URL + API Key, Live Validation)
**Status:** ⏳ Pending

### User Story
> As a user, I want to add this integration by entering my delay-meter instance's URL and my API key, so that HA can start polling my account's Observations.

### Acceptance Criteria
- [ ] Config flow form has exactly two fields: base URL, API key.
- [ ] On submit, makes one live call via the Story 2 API client to validate both together (no separate validation calls).
- [ ] `DelayMeterConnectionError` (unreachable host, or reachable-but-non-delay-meter response) → `cannot_connect` error attached to the base-URL field.
- [ ] `DelayMeterAuthError` (`401`) → `invalid_auth` error attached to the API-key field.
- [ ] `DelayMeterUnknownError` (`500`/unexpected) → `unknown` form-level error (not attached to a specific field).
- [ ] On success, creates a config entry storing base URL and API key.
- [ ] Config entry unique ID is derived from the base URL (prevents adding the same delay-meter instance twice).

### API Contract
```
Uses Story 2's client: GET {base_url}/api/v1/observations
Success (200) → config entry created
401 → invalid_auth (API-key field)
connection failure / malformed response → cannot_connect (base-URL field)
500 / other → unknown (form-level)
```

### Implementation Tasks
- [ ] `custom_components/delay_meter/config_flow.py`: `ConfigFlow` with `async_step_user`.
- [ ] Reuse Story 2's client and exception taxonomy for validation — no duplicated HTTP logic.
- [ ] `strings.json` entries for the two fields and the three error codes (English copy; full localization scaffold is Story 12, but these initial strings ship with this story since the flow needs them to be usable).

### Testing
- [ ] Test: valid URL + key → config entry created.
- [ ] Test: unreachable URL → `cannot_connect` on URL field.
- [ ] Test: reachable but non-delay-meter response → `cannot_connect` on URL field.
- [ ] Test: bad/revoked key → `invalid_auth` on API-key field.
- [ ] Test: `500` during validation → `unknown` form-level error.
- [ ] Test: duplicate base URL is rejected/aborted.

---
<!-- End of template -->
