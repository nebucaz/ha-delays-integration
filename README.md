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
