# One HA Device per ConfigEntry, not per Observation/Trip

All Observation and Trip sensor entities are grouped under a single HA Device representing the connected delay-meter account/instance, rather than minting a separate Device per Observation or per Trip.

Considered creating a Device per Observation/Trip so each ("S8 to Bern", "Basel → Milano") stood out in HA's device list. Rejected: HA's own developer guidelines treat a Device as a physical or logical thing being integrated with — here, one delay-meter account — not a wrapper per data row. Per-Observation devices would pollute the device registry and device picker with many degenerate single-entity devices for no real grouping benefit; users can still group via Areas/Labels on dashboards.
