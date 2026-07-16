---
<!-- Story Template — copy from here -->
---

## Story 5: DataUpdateCoordinator (Polling, 429/401 Handling)
**Status:** ⏳ Pending

### User Story
> As the integration, I want one `DataUpdateCoordinator` per config entry that polls delay-meter on a fixed interval and handles rate-limit/auth failures per the documented contract, so entities always reflect live (or clearly stale/unavailable) data.

### Acceptance Criteria
- [ ] One `DataUpdateCoordinator` instance created per config entry in `async_setup_entry` (`custom_components/delay_meter/__init__.py`).
- [ ] Poll interval is a fixed constant of 120 seconds (not read from config entry options — not user-configurable in v1).
- [ ] Each refresh makes exactly one call via the Story 2 client (`GET /api/v1/observations`) and stores the full parsed result (`observations`, `trips`) as `coordinator.data`.
- [ ] On `DelayMeterAuthError`, the coordinator raises `ConfigEntryAuthFailed` (not a generic `UpdateFailed`) — triggers Story 6's reauth flow. Does not retry.
- [ ] On `DelayMeterRateLimitError`, the coordinator's next refresh is scheduled after exactly the `Retry-After` seconds value from the exception, overriding the normal 120s interval for that one retry only.
- [ ] On `DelayMeterConnectionError`/`DelayMeterUnknownError`, the coordinator raises `UpdateFailed` (standard HA transient-failure handling — entities go `unavailable`, normal 120s retry cadence resumes).

### API Contract
```
Uses Story 2's client: GET {base_url}/api/v1/observations
401 → ConfigEntryAuthFailed (no retry, triggers reauth)
429 → reschedule next poll after Retry-After seconds
500 / connection failure → UpdateFailed (standard coordinator retry)
```

### Implementation Tasks
- [ ] `custom_components/delay_meter/coordinator.py`: `DelayMeterCoordinator(DataUpdateCoordinator)`.
- [ ] Wire coordinator into `async_setup_entry`; store on `entry.runtime_data` (or `hass.data[DOMAIN]`, per current HA convention).
- [ ] Implement the three-way exception handling above in `_async_update_data`.

### Testing
- [ ] Test: successful poll populates `coordinator.data` with parsed observations/trips.
- [ ] Test: `401` response raises `ConfigEntryAuthFailed`.
- [ ] Test: `429` response schedules the next refresh using the fixture's `Retry-After` value, not the default 120s.
- [ ] Test: `500`/connection failure raises `UpdateFailed`, coordinator's `last_update_success` is `False`.

---
<!-- End of template -->
