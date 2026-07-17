---
<!-- Story Template — copy from here -->
---

## Story 11: Diagnostics with API-Key Redaction
**Status:** ✅ Completed

### User Story
> As a user filing a bug report, I want HA's built-in diagnostics download to include useful debug info without exposing my API key, so that I can safely share it.

### Acceptance Criteria
- [x] `async_get_config_entry_diagnostics` implemented, returning config entry data plus the current `coordinator.data` snapshot.
- [x] API key value is redacted via `homeassistant.components.diagnostics.async_redact_data` (or equivalent) before being included in the output — never appears in plaintext in the diagnostics payload.
- [x] Base URL is included unredacted (not sensitive — needed for debugging connectivity issues).
- [x] No other integration code path (regular `_LOGGER` calls anywhere in the codebase) logs the raw API key or `Authorization` header value.

### Implementation Tasks
- [x] `custom_components/delay_meter/diagnostics.py`: `async_get_config_entry_diagnostics`.
- [x] Define a redaction key set (e.g. `TO_REDACT = {"api_key"}`) applied via `async_redact_data`.

### Testing
- [x] Test: diagnostics output for a config entry with a known test API key does not contain that key's raw value anywhere in the serialized output.
- [x] Test: diagnostics output does include the base URL and current coordinator data (proves it's still useful for debugging).
- [x] Repo-wide grep-style test/lint check (or manual review note) confirming no `_LOGGER` call formats in the raw API key.

---
<!-- End of template -->
