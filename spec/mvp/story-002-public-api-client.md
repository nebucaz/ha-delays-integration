---
<!-- Story Template — copy from here -->
---

## Story 2: Public API Client & Exception Taxonomy
**Status:** ✅ Completed

### User Story
> As the integration, I want a single async client module wrapping `GET /api/v1/observations`, so that config flow and the coordinator both get consistent, typed error handling without duplicating HTTP/parsing logic.

### Acceptance Criteria
- [x] One async function/class calls `GET {base_url}/api/v1/observations` with header `Authorization: Bearer <api_key>`.
- [x] On `200`, returns parsed `observations: list[Observation]` and `trips: list[Trip]` (Trip parsing may be minimal/pass-through — no Trip entities consume it yet, per ADR 0002).
- [x] Raises a distinct exception type per outcome: `DelayMeterAuthError` (`401`), `DelayMeterRateLimitError` (`429`, carries the parsed `Retry-After` integer-seconds value), `DelayMeterConnectionError` (network failure, timeout, or non-JSON/unexpected-schema response), `DelayMeterUnknownError` (`500` or any other unexpected status).
- [x] `Observation` fields parsed: `id`, `name`, `type`, `status`, `delay_minutes`, `has_cancellation`, `aimed_departure_time`, `created_at`, `line_ref`, `origin_stop_ref`, `stop_point_ref`, `direction_name`.
- [x] Empty-account response (`{"observations":[],"trips":[]}`) parses to empty lists without error — no null-guards needed per kickstart §4.
- [x] The raw API key is never included in any `_LOGGER` call, exception message, or `str()`/`repr()` of the client or its exceptions.
- [x] Client does not hardcode a host — `base_url` is a required constructor/call argument (kickstart §2: self-hosted, no fixed domain).

### API Contract
```
GET {base_url}/api/v1/observations
Authorization: Bearer dm_<64 hex chars>

Response 200:
{ "observations": [...], "trips": [...] }

Errors:
  401 — {"error": "unauthorized"}
  429 — {"error": "rate limit exceeded"}, Retry-After: "<int seconds>"
  500 — {"error": "query failed"}
```

### Implementation Tasks
- [x] `custom_components/delay_meter/api.py`: async client using HA's shared `aiohttp` session (`async_get_clientsession`).
- [x] `custom_components/delay_meter/exceptions.py`: exception taxonomy above.
- [x] `custom_components/delay_meter/models.py` (or dataclasses inline): `Observation` type per field table.
- [x] Explicit `Retry-After` parsing as `int(header_value)` — kickstart §5 confirms it's a plain integer-seconds string, not an HTTP-date.

### Testing
- [x] Unit tests per exception path (`401`, `429` with `Retry-After` parsing, `500`, connection failure, malformed JSON).
- [x] Unit test for empty-account response.
- [x] Unit test for a populated response asserting all `Observation` fields parse correctly.
- [x] Test asserting no log line or exception message contains the raw API key value used in the test fixture.

---
<!-- End of template -->
