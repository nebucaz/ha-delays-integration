---
<!-- Story Template — copy from here -->
---

## Story 1: Integration Scaffold & Dev Tooling
**Status:** ✅ Completed

### User Story
> As a developer, I want a standard HA custom-integration project skeleton with test tooling wired up, so that every subsequent story has a place to add code and tests.

### Acceptance Criteria
- [x] `custom_components/delay_meter/manifest.json` exists, declaring `domain: delay_meter`, `name`, `codeowners`, `iot_class: cloud_polling`, `requirements`.
- [x] `custom_components/delay_meter/__init__.py` exists with `async_setup_entry`/`async_unload_entry` stubs (no coordinator logic yet — that's Story 5).
- [x] `custom_components/delay_meter/const.py` holds `DOMAIN = "delay_meter"` and other shared constants.
- [x] `tests/` directory mirrors `custom_components/delay_meter/` structure.
- [x] `pytest-homeassistant-custom-component` and `pytest` are declared as dev dependencies (`requirements_test.txt`); a bare `pytest` run passes cleanly (zero tests collected before Stories 2/3 added real tests — verified at scaffold time, now superseded by real coverage).
- [x] Repo has a documented way to run tests (`pytest` command in `README.md`).

### Implementation Tasks
- [x] Create `custom_components/delay_meter/` package layout per `CLAUDE.md`'s documented conventions.
- [x] Add `manifest.json`, `const.py`, `__init__.py` stubs.
- [x] Add dev dependency management (`requirements_test.txt`) including `pytest-homeassistant-custom-component`.
- [x] Add `tests/__init__.py` and confirm `pytest` runs cleanly.

### Testing
- [x] `pytest` runs with no errors.

---
<!-- End of template -->
