---
<!-- Story Template — copy from here -->
---

## Story 1: Integration Scaffold & Dev Tooling
**Status:** ⏳ Pending

### User Story
> As a developer, I want a standard HA custom-integration project skeleton with test tooling wired up, so that every subsequent story has a place to add code and tests.

### Acceptance Criteria
- [ ] `custom_components/delay_meter/manifest.json` exists, declaring `domain: delay_meter`, `name`, `codeowners`, `iot_class: cloud_polling`, `requirements`.
- [ ] `custom_components/delay_meter/__init__.py` exists with `async_setup_entry`/`async_unload_entry` stubs (no coordinator logic yet — that's Story 5).
- [ ] `custom_components/delay_meter/const.py` holds `DOMAIN = "delay_meter"` and other shared constants.
- [ ] `tests/` directory mirrors `custom_components/delay_meter/` structure.
- [ ] `pytest-homeassistant-custom-component` and `pytest` are declared as dev dependencies and a bare `pytest` run passes with zero tests collected (proves the harness itself works before any real tests exist).
- [ ] Repo has a documented way to run tests (e.g. `pytest` command in README or `CLAUDE.md`).

### Implementation Tasks
- [ ] Create `custom_components/delay_meter/` package layout per `CLAUDE.md`'s documented conventions.
- [ ] Add `manifest.json`, `const.py`, `__init__.py` stubs.
- [ ] Add dev dependency management (e.g. `requirements_test.txt` or `pyproject.toml` dev group) including `pytest-homeassistant-custom-component`.
- [ ] Add `tests/__init__.py` and confirm `pytest` runs cleanly.

### Testing
- [ ] `pytest` runs with no errors (zero tests is acceptable at this stage).

---
<!-- End of template -->
