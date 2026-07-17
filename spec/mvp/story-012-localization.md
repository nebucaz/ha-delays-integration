---
<!-- Story Template — copy from here -->
---

## Story 12: Localization Scaffold (English)
**Status:** ✅ Completed

### User Story
> As a future contributor, I want this integration's strings set up through HA's native translation pipeline, so that additional languages can be added later through HA's normal community-translation process — independent of delay-meter's own supported language set (en/de/fr/it).

### Acceptance Criteria
- [x] `custom_components/delay_meter/strings.json` contains all config-flow strings (Story 4's fields/errors, Story 6's reauth step) and entity naming patterns (Stories 8–10), in English.
- [x] `custom_components/delay_meter/translations/en.json` is generated/present and matches `strings.json` (HA's standard structure).
- [x] No string content is copied from or coupled to delay-meter's own web-app translation files — this integration's strings are authored independently.
- [x] `manifest.json`/repo docs note that additional languages are welcome via HA's normal translation contribution process (not a v1 deliverable).

### Implementation Tasks
- [x] Consolidate all user-facing strings introduced in Stories 4, 6, 8, 9, 10 into `strings.json`.
- [x] Generate `translations/en.json` from `strings.json` per HA tooling conventions.

### Testing
- [x] Test: HA's config-flow/translation validation (e.g. `script.hassfest` or the project's existing lint step) passes against `strings.json`/`translations/en.json`.
- [x] Manual check: every user-facing string introduced in prior stories has a corresponding `strings.json` entry (no hardcoded English strings bypassing the translation system).

---
<!-- End of template -->
