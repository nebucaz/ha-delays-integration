---
<!-- Story Template — copy from here -->
---

## Story 10: Observation Cancelled Binary Sensor
**Status:** ✅ Completed

### User Story
> As a user, I want a binary sensor per Observation that turns on when it's cancelled, so that I can trigger automations directly off entity state rather than templating an attribute.

### Acceptance Criteria
- [x] One `binary_sensor.<observation_name>_cancelled` entity created per `Observation`, same coverage rule as Stories 8/9 (all three `type` values, uniform treatment).
- [x] `unique_id` derived from `observation.id` with a distinct suffix (e.g. `f"{observation.id}_cancelled"`).
- [x] `device_class = BinarySensorDeviceClass.PROBLEM`, state = `observation.has_cancellation` (`on` when `true`).
- [x] Entity belongs to the single Device from Story 7.
- [x] Same dynamic add/remove behavior as Stories 8/9.

### Implementation Tasks
- [x] `custom_components/delay_meter/binary_sensor.py`: `DelayMeterCancelledBinarySensor(CoordinatorEntity, BinarySensorEntity)`.
- [x] `async_setup_entry` for the binary_sensor platform.

### Testing
- [x] Test: populated fixture produces one cancelled binary_sensor per Observation with correct on/off state.
- [x] Test: `unique_id` does not collide with Stories 8/9's `unique_id`s for the same Observation.

---
<!-- End of template -->
