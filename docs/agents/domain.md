# Domain Docs

How engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **`CONTEXT.md`** at the repo root — canonical domain glossary (Planned Journey, Estimated Journey, Delay, Stop, etc.)
- **`docs/adr/`** — read ADRs that touch the area you're about to work in.

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest creating them upfront. The producer skill (`/grill-with-docs`) creates them lazily when terms or decisions actually get resolved.

## File structure

Single-context repo:

```
/
├── CONTEXT.md
├── docs/adr/
│   ├── 0001-*.md
│   └── ...
└── prototype/
```

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `CONTEXT.md`. Don't drift to synonyms the glossary explicitly avoids.

Key terms from this domain:
- **Planned Journey** (`DatedVehicleJourney` in SIRI-PT) — the scheduled timetable entry
- **Estimated Journey** (`EstimatedVehicleJourney` in SIRI-ET) — the real-time prediction
- **Delay** — `ExpectedDepartureTime − AimedDepartureTime` at a given stop
- **Stop** (`StopPointRef`) — identified by SLOID (e.g. `ch:1:sloid:8058` for Urtenen)
- **SIRI-PT** — Production Timetable feed (planned)
- **SIRI-ET** — Estimated Timetable feed (real-time)

If the concept you need isn't in the glossary yet, that's a signal — either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/grill-with-docs`).

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0002 — but worth reopening because…_
