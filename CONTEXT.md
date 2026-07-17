# ha-delays-integration

A Home Assistant custom integration that polls delay-meter's Public API and exposes Swiss public transport delay status as HA sensor entities.

## Language

### delay-meter domain (wire contract — adopted verbatim from delay-meter's own `CONTEXT.md`)

**Observation**:
One entry per Line, Journey, or Segment a delay-meter account is directly watching; the unit of live delay status returned by the Public API. All three `type` values (`line`, `journey`, `segment`) map to the same uniform set of HA entities — `type` is deliberately not used to branch entity behavior (see relationships). Maps to three HA entities: a status sensor (enum), a delay sensor (numeric minutes, split out for graphing/statistics), and a cancelled binary_sensor (`device_class: problem`).
_Avoid_: Watch, subscription, tracker.

**Trip**:
A saved multi-leg itinerary composed of one or more Journey Options, each rendered live in parallel.
_Avoid_: Route, journey (see Journey Option), itinerary.

**Journey Option**:
One complete alternative way of making a Trip (e.g. "direct" vs "1 transfer"), composed of an ordered sequence of Legs.
_Avoid_: Route option, alternative.

**Leg**:
One ride within a Journey Option; may be "resolved" (matched to a live SIRI journey, has status) or "unresolved" (no match yet, status fields absent).
_Avoid_: Segment (a Segment is delay-meter's internal backing Observation for a resolved Leg, not the Leg itself — distinct term, don't conflate).

**Line Status**:
The enum describing live delay state — `on_time`, `minor_delay`, `delayed`, `severely_delayed`, `cancelled` — computed live by delay-meter at request time.
_Avoid_: State, health.

**API Key**:
The long-lived Bearer credential (`dm_<64 hex>`) a delay-meter user generates on their Profile page to authenticate this integration's requests.
_Avoid_: Token, secret (delay-meter's own docs deliberately avoid these to prevent ambiguity with an internal SIRI token).

### This repo's own architecture (HA integration layer — distinct from delay-meter's domain)

**Coordinator**:
The `DataUpdateCoordinator` instance owned by a ConfigEntry that polls `GET /api/v1/observations` and fans results out to entities.

**ConfigEntry**:
One configured delay-meter instance connection (base URL + API Key) as HA's config-entry system models it.

**Device**:
The single HA registry Device representing a connected delay-meter account; all Observation/Trip sensor entities belong to it (see ADR 0001 — deliberately not one Device per Observation/Trip).

## Relationships

- A delay-meter **ConfigEntry** owns exactly one **Coordinator** and exactly one **Device**.
- A **Coordinator** polls one endpoint and yields all of an account's **Observations** and **Trips** in a single call.
- A **Trip** contains one or more **Journey Options**; a **Journey Option** contains an ordered sequence of **Legs**.
- A resolved **Leg** has a **Line Status**; an unresolved **Leg** has none.

## Flagged ambiguities

- "Segment" appears in the delay-meter API/domain as an Observation `type` value and as the internal backing entity for a resolved Leg — it is never a synonym for Leg itself. Kept distinct to avoid conflating the wire-level Observation type with the Trip-structure concept.

## Open questions (blocking)

- **Trip/Journey Option entities are out of MVP scope.** Unlike `Observation`, which has a stable `id` deliberately designed to solve HA's `unique_id` problem, neither `Trip` (id is widget-scoped, not permanent — see kickstart §4) nor `JourneyOption` (no id field at all, only a `label`) nor `Leg` (no identity at all) give this integration anything stable enough to key entity identity on without either entity-history discontinuity or label-collision risk. Filed as a feature request against delay-meter (stable id on JourneyOption/Leg) rather than worked around on the HA side — see [nebucaz/delay-meter#20](https://github.com/nebucaz/delay-meter/issues/20). MVP ships **Observation sensors only**; Trip support is a follow-up release once resolved upstream.
