# ha-delays-integration
Delay-Meter Integration for Homeassistant

## Development

The integration lives under `custom_components/delay_meter/`; tests live under `tests/`.

Requires Python 3.13 (matches the range supported by the current Home Assistant release).

```sh
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements_test.txt

pytest
```

Tests run against recorded fixtures in `tests/fixtures/` via `aioresponses` — no live delay-meter instance is required.

## Localization

`custom_components/delay_meter/strings.json` and `translations/en.json` ship English-only for v1, authored independently of delay-meter's own web-app translations. Additional languages are welcome through Home Assistant's normal community-translation process (Lokalise), not as a v1 deliverable.
