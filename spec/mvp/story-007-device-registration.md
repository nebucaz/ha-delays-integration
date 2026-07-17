---
<!-- Story Template — copy from here -->
---

## Story 7: Device Registration (One per ConfigEntry)
**Status:** ✅ Completed

### User Story
> As a user, I want all of this integration's entities grouped under one Device representing my delay-meter account, so that my HA device list isn't cluttered with one device per Observation (ADR 0001).

### Acceptance Criteria
- [x] Exactly one `DeviceInfo` is registered per config entry, identified by `(DOMAIN, entry.entry_id)`.
- [x] Device name is derived from the config entry (e.g. the base URL or a user-editable title), not from any individual Observation.
- [x] No per-Observation or per-Trip `DeviceInfo` is created anywhere in the codebase.
- [x] All entities added in Stories 8–10 declare this same `DeviceInfo` via their `device_info` property.

### Implementation Tasks
- [x] Add a shared `DeviceInfo` builder (e.g. in `coordinator.py` or a small `device.py`) used by every entity class.
- [x] Document in code (one-line comment, not a docstring block) that this is deliberate per ADR 0001, to stop a future contributor "fixing" it into per-Observation devices.

### Testing
- [x] Test: after setup with N Observations, exactly one device is present in the device registry for the config entry.

---
<!-- End of template -->
