# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

MVP implementation is complete per `spec/mvp/plan.md`: Sprint 1 (Stories 1-3: scaffold, API client, test fixture harness), Sprint 2 (Stories 4-6: config flow, coordinator, reauth), Sprint 3 (Stories 7-10: device registration, status/delay sensors, cancelled binary sensor), and Sprint 4 (Stories 11-12: diagnostics with API-key redaction, localization scaffold) are all done — `custom_components/delay_meter/` has a manifest, `__init__.py`, `const.py`, `api.py`, `exceptions.py`, `models.py`, `config_flow.py`, `coordinator.py`, `device.py`, `entity.py`, `sensor.py`, `binary_sensor.py`, `diagnostics.py`, `strings.json`, and `translations/en.json`; `tests/` has a full pytest suite with recorded-fixture mocking. Run tests with `pytest` after `pip install -r requirements_test.txt` (see `README.md`).

## Project intent

A Home Assistant custom integration ("Delay-Meter Integration for Home Assistant") that will track/report delays as sensor entities.

## Conventions to follow once code is added

Home Assistant custom integrations follow a standard layout and lifecycle that should be used when scaffolding this project:

- Integration code lives under `custom_components/<domain>/` with `manifest.json`, `__init__.py`, `config_flow.py` (if UI-configurable), and one file per platform (e.g. `sensor.py`).
- `manifest.json` declares `domain`, `name`, `codeowners`, `requirements`, and `iot_class`.
- Use HA's `DataUpdateCoordinator` pattern for polling external delay data sources rather than ad hoc polling in each entity.
- Config/options should go through HA's config entry / config flow system, not YAML, unless there's a specific reason to support YAML import.
- Tests belong under `tests/` mirroring the `custom_components/<domain>/` structure, using `pytest-homeassistant-custom-component`.
- Follow Home Assistant's integration quality scale and developer style guide (type hints throughout, async I/O only, no blocking calls in the event loop).

## Agent skills

### Issue tracker

Issues and PRDs live as GitHub issues in `nebucaz/ha-delays-integration`, managed via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Canonical triage roles map 1:1 to identical label strings (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context repo: one `CONTEXT.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.
