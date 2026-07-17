# Home Assistant Integration MVP — Plan

## Problem
`ha-delays-integration` needs to become a working Home Assistant custom integration that polls delay-meter's Public API (`GET /api/v1/observations`) and surfaces live Swiss public transport delay status as HA entities, so HA automations can react to delays (flash a light, send a notification before a delayed departure, etc.). The domain contract and constraints are fully specified in `ha_integration_kickstart.md` (handed over from the delay-meter repo); the HA-side architecture decisions were resolved in a `grill-with-docs` session and recorded in `CONTEXT.md` and `docs/adr/`.

---

## Solution
Ship a standard HA custom integration (`custom_components/delay_meter/`) built around a single `DataUpdateCoordinator` per config entry that polls the one available endpoint, and maps each `Observation` the account owns to three HA entities (status, delay, cancelled). Trip/Journey Option support is explicitly deferred — see ADR 0002 — because delay-meter's API doesn't yet expose a stable identity for those objects ([delay-meter#20](https://github.com/nebucaz/delay-meter/issues/20)).

---

## Architecture, Decisions (ADR)

| Concern | Decision |
|---------|----------|
| Device topology | One HA Device per ConfigEntry, not per Observation/Trip — [ADR 0001](../../docs/adr/0001-one-device-per-config-entry.md) |
| Trip/JourneyOption scope | Out of MVP, blocked on upstream stable id — [ADR 0002](../../docs/adr/0002-trips-out-of-mvp-scope.md) |
| Observation entity shape | 3 entities per Observation: `sensor.<x>_status` (enum), `sensor.<x>_delay` (numeric minutes), `binary_sensor.<x>_cancelled` (`device_class: problem`) — see `CONTEXT.md` |
| `unique_id` | `Observation.id` (UUID) — never `line_ref` (explicitly non-stable per kickstart §4) |
| Poll interval | Fixed ~120s, not user-configurable in v1 |
| Auth failure (401) | HA's standard reauth flow (`ConfigEntryAuthFailed`), not a Repair issue |
| Rate limit (429) | Back off using the exact numeric `Retry-After` value for that one retry |
| Localization | HA-native `strings.json`/translations pipeline, English-only for v1 — not tied to delay-meter's own en/de/fr/it set |
| Testing | Recorded/mocked fixtures of `GET /api/v1/observations`, no live docker-compose delay-meter instance in CI |

---

## Implementation & Test Strategy
Build bottom-up: a typed API client and its test fixtures first (nothing else can be tested without them), then the config-flow/coordinator data-flow skeleton, then the entity platforms that consume coordinator data, then cross-cutting polish (diagnostics, localization). Every story's tests run against recorded JSON fixtures via `pytest-homeassistant-custom-component`; no story requires a live delay-meter instance.

---

## Risk Assessment & Rollback

* **Risk:** delay-meter's Public API response shape changes without notice (kickstart §11: no versioning/deprecation policy exists yet).
  **Mitigation:** API client (Story 2) isolates all response parsing behind one module; a shape change is a contained fix there, not a scattered one.
* **Risk:** Trip/JourneyOption support stays permanently blocked if delay-meter never adds a stable id.
  **Mitigation:** Accepted and scoped out per ADR 0002 — MVP does not depend on it shipping.
* **Risk:** API key leaks via logs or diagnostics.
  **Mitigation:** Enforced as an explicit acceptance criterion on both Story 2 (client) and Story 11 (diagnostics) — raw key must never reach `_LOGGER` or an unredacted diagnostics payload.
* **Rollback Plan:** Each story ships behind normal git history on the `mvp` branch; reverting any single story's commit does not break earlier stories, since the dependency graph below is strictly layered.

---

## Story Status Legend

| Symbol | Meaning |
|--------|---------|
| ⏳ | Pending — not started |
| 🔄 | In Progress — currently being worked on |
| 🧪 | Testing — implementation complete, awaiting verification |
| ✅ | Completed — implemented and verified |

## Sprint 1: Foundation (Stories 1–3)

| Story | Title | File | Status |
|-------|-------|------|--------|
| 1 | Integration Scaffold & Dev Tooling | [story-001-integration-scaffold.md](story-001-integration-scaffold.md) | ✅ |
| 2 | Public API Client & Exception Taxonomy | [story-002-public-api-client.md](story-002-public-api-client.md) | ✅ |
| 3 | Recorded Test Fixture Harness | [story-003-test-fixture-harness.md](story-003-test-fixture-harness.md) | ✅ |

**Sprint goal**: Establish the project skeleton, a typed API client covering delay-meter's full response/error contract, and deterministic recorded fixtures — so every later story can be built and tested with no live delay-meter instance.

## Sprint 2: Setup & Data Flow (Stories 4–6)

| Story | Title | File | Status |
|-------|-------|------|--------|
| 4 | Config Flow (URL + API Key, Live Validation) | [story-004-config-flow.md](story-004-config-flow.md) | ✅ |
| 5 | DataUpdateCoordinator (Polling, 429/401 Handling) | [story-005-coordinator.md](story-005-coordinator.md) | ✅ |
| 6 | Reauth Flow on 401 | [story-006-reauth-flow.md](story-006-reauth-flow.md) | ✅ |

**Sprint goal**: A user can add the integration (URL + API key), the coordinator polls on a fixed interval, and both rate-limit and auth-failure cases are handled per delay-meter's documented contract.

## Sprint 3: Entities (Stories 7–10)

| Story | Title | File | Status |
|-------|-------|------|--------|
| 7 | Device Registration (One per ConfigEntry) | [story-007-device-registration.md](story-007-device-registration.md) | ✅ |
| 8 | Observation Status Sensor | [story-008-status-sensor.md](story-008-status-sensor.md) | ✅ |
| 9 | Observation Delay Sensor | [story-009-delay-sensor.md](story-009-delay-sensor.md) | ✅ |
| 10 | Observation Cancelled Binary Sensor | [story-010-cancelled-binary-sensor.md](story-010-cancelled-binary-sensor.md) | ✅ |

**Sprint goal**: Every Observation in the authenticated account is live in HA as three entities, grouped under one Device per ConfigEntry per ADR 0001.

## Sprint 4: Polish (Stories 11–12)

| Story | Title | File | Status |
|-------|-------|------|--------|
| 11 | Diagnostics with API-Key Redaction | [story-011-diagnostics.md](story-011-diagnostics.md) | ✅ |
| 12 | Localization Scaffold (English) | [story-012-localization.md](story-012-localization.md) | ✅ |

**Sprint goal**: Ship-ready polish — safe diagnostics for bug reports, and the HA-native translation scaffold in place for future non-English contributions.

---

## Dependency Graph

```
1 (Scaffold)
 └──► 2 (API Client)
       └──► 3 (Test Fixture Harness)
       └──► 4 (Config Flow)
             └──► 5 (Coordinator)
                   └──► 6 (Reauth Flow)
                   └──► 7 (Device Registration)
                         └──► 8 (Status Sensor)
                         └──► 9 (Delay Sensor)
                         └──► 10 (Cancelled Binary Sensor) ──► 12 (Localization)
                   └──► 11 (Diagnostics)
```

Stories 8, 9, and 10 can be implemented in parallel once 7 is done (same coordinator data, independent entity classes). Story 11 only needs 4 and 5 (config entry + coordinator data to redact), not the entity stories. Story 12 should come last since it needs the final set of config-flow and entity strings to translate.

---

## Traceability

| Source item (`ha_integration_kickstart.md` / grill-with-docs session) | Story |
|---|---|
| §2 Config flow: base URL + API key, live validation | Story 4 |
| §5 Error envelope, `401`/`429`/`500` handling in the client | Story 2 |
| §6 Poll interval sizing (fixed ~120s) | Story 5 |
| ADR 0001: one Device per ConfigEntry | Story 7 |
| Entity shape: status/delay/cancelled per Observation | Stories 8, 9, 10 |
| §5 design implication: reauth on 401, not silent retry | Story 6 |
| §5 design implication: respect `Retry-After` exactly on 429 | Story 5 |
| §10.7 Diagnostics/logging without leaking the API key | Stories 2, 11 |
| §10.9 Localization strategy | Story 12 |
| §10.10 Testing strategy (recorded fixtures, not live instance) | Story 3 |
| ADR 0002 + [delay-meter#20](https://github.com/nebucaz/delay-meter/issues/20): Trip/JourneyOption support | Explicitly out of scope — no story |

---

## Definition of Done

A story is **done** when:
- All acceptance criteria are checked
- All specified tests pass (`pytest` against recorded fixtures, no live delay-meter instance)
- No debug `print` statements or raw API-key logging left in the code
- Code follows HA's integration quality scale / developer style guide (type hints, async I/O only, no blocking calls in the event loop) per `CLAUDE.md`
