---
<!-- Story Template — copy from here -->
---

## Story 9: Observation Delay Sensor
**Status:** ✅ Completed

### User Story
> As a user, I want a numeric sensor per Observation showing minutes of delay, so that I can graph delay trends over time on my HA dashboard (attributes don't get history graphs/statistics in HA — this needs to be a real sensor state).

### Acceptance Criteria
- [x] One `sensor.<observation_name>_delay` entity created per `Observation`, same coverage rule as Story 8 (all three `type` values, uniform treatment).
- [x] `unique_id` derived from `observation.id` with a distinct suffix from the status sensor (e.g. `f"{observation.id}_delay"`) so it doesn't collide with Story 8's `unique_id`.
- [x] State = `observation.delay_minutes` (numeric), `native_unit_of_measurement = "min"`, `state_class = SensorEntity.MEASUREMENT` (enables HA long-term statistics).
- [x] Entity belongs to the single Device from Story 7.
- [x] Same dynamic add/remove behavior as Story 8.

### Implementation Tasks
- [x] `custom_components/delay_meter/sensor.py`: `DelayMeterDelaySensor(CoordinatorEntity, SensorEntity)` alongside Story 8's class in the same platform module.
- [x] Register in the same `async_setup_entry` as Story 8 (one platform setup adding both entity types per Observation).

### Testing
- [x] Test: populated fixture produces one delay sensor per Observation with correct numeric state and unit.
- [x] Test: `unique_id` does not collide with the status sensor's `unique_id` for the same Observation.
- [x] Test: `state_class` is set correctly so HA would record long-term statistics for it.

---
<!-- End of template -->
