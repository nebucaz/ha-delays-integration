# Trip/Journey Option entities are out of MVP scope

Neither `Trip.id` (widget-scoped, not permanent across reconfiguration) nor `JourneyOption` (no id field, only a `label`) nor `Leg` (no identity at all) give this integration a stable enough key for HA's `unique_id` without either entity-history discontinuity (keying on `Trip.id`) or a label-collision risk (keying on `Trip.label`).

Considered accepting the `Trip.id`+index workaround for v1 and migrating later once delay-meter adds stable ids. Rejected: shipping a keying scheme already known to be temporary just relocates the history-discontinuity problem from delay-meter's side to HA's side a second time, when the eventual migration happens. Filed [nebucaz/delay-meter#20](https://github.com/nebucaz/delay-meter/issues/20) requesting a stable `JourneyOption`/`Leg` id, and deferred all Trip support to a follow-up release pending that. MVP ships Observation sensors only.
