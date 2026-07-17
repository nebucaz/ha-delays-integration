---
<!-- Story Template — copy from here -->
---

## Story 8: Observation Status Sensor
**Status:** ✅ Completed

### User Story
> As a user, I want a sensor per Observation showing its current delay status, so that I can build automations and dashboard cards off it directly.

### Acceptance Criteria
- [x] One `sensor.<observation_name>_status` entity created per `Observation` in `coordinator.data.observations`, for all three `type` values (`line`, `journey`, `segment`) uniformly — no type-conditional entity logic.
- [x] `unique_id = observation.id` (the UUID) — never `line_ref`.
- [x] `device_class = SensorDeviceClass.ENUM`, `options = ["on_time", "minor_delay", "delayed", "severely_delayed", "cancelled"]`, state = `observation.status`.
- [x] Attributes: `aimed_departure_time`, `direction_name`, `line_ref` (attribute description/name notes it is non-stable/cross-reference-only, per kickstart §4 caveat), `has_cancellation`.
- [x] Entity belongs to the single Device from Story 7.
- [x] New Observations appearing on a later poll get new entities added dynamically (no HA restart required); Observations that disappear from the API response are handled per HA's standard coordinator entity-removal pattern.

### Implementation Tasks
- [x] `custom_components/delay_meter/sensor.py`: `DelayMeterStatusSensor(CoordinatorEntity, SensorEntity)`.
- [x] `async_setup_entry` for the sensor platform, iterating `coordinator.data.observations`.
- [x] Dynamic entity addition for Observations discovered after initial setup (listen for coordinator updates, diff known IDs).

### Testing
- [x] Test: populated fixture produces one status sensor per Observation with correct state/attributes.
- [x] Test: empty-account fixture produces zero status sensors, no error.
- [x] Test: `unique_id` matches `observation.id` exactly.
- [x] Test: a newly-appearing Observation on a subsequent poll results in a new entity without restart.

---
<!-- End of template -->
