---
<!-- Story Template — copy from here -->
---

## Story 3: Recorded Test Fixture Harness
**Status:** ✅ Completed

### User Story
> As a developer, I want a shared set of recorded `GET /api/v1/observations` response fixtures and a mocked-HTTP test helper, so that every later story tests against the real documented contract without needing a live delay-meter instance.

### Acceptance Criteria
- [x] Fixture files (JSON) exist for: populated account (matching kickstart §4's example), empty account (`{"observations":[],"trips":[]}`), `401` error body, `429` error body (plus a way to set the `Retry-After` header value per test), `500` error body, and a malformed/non-delay-meter response (e.g. HTML or unexpected JSON shape) for the `cannot_connect` path.
- [x] A shared pytest fixture/helper mocks the HTTP layer (e.g. `aioresponses` or `aiohttp` test utils) so any test can select one of the above scenarios by name.
- [x] Fixtures live under `tests/fixtures/` (or equivalent) and are reused by Stories 2, 4, 5, 6, 11 — no story duplicates its own ad hoc response JSON.

### Implementation Tasks
- [x] Add `aioresponses` (or chosen mocking lib) as a test dependency.
- [x] `tests/fixtures/observations_populated.json`, `observations_empty.json`, `error_401.json`, `error_429.json`, `error_500.json`, `malformed_response.html` (or similar).
- [x] `tests/conftest.py`: fixture(s) to load and register a chosen scenario against the mocked HTTP layer for a given test.

### Testing
- [x] A smoke test proves each fixture loads and the mock returns the expected status/body when selected.

---
<!-- End of template -->
