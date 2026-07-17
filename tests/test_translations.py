"""Tests for Story 12: the strings.json/translations/en.json localization scaffold."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

INTEGRATION_DIR = Path(__file__).parent.parent / "custom_components" / "delay_meter"
STRINGS_PATH = INTEGRATION_DIR / "strings.json"
TRANSLATIONS_EN_PATH = INTEGRATION_DIR / "translations" / "en.json"


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _key_paths(data: Any, prefix: str = "") -> set[str]:
    """Flatten a nested dict into the set of its leaf key paths (dot-separated)."""
    if not isinstance(data, dict):
        return {prefix}
    paths: set[str] = set()
    for key, value in data.items():
        child_prefix = f"{prefix}.{key}" if prefix else key
        paths |= _key_paths(value, child_prefix)
    return paths


def test_strings_json_is_valid_json() -> None:
    """strings.json parses as valid JSON."""
    assert _load(STRINGS_PATH)


def test_translations_en_json_is_valid_json() -> None:
    """translations/en.json parses as valid JSON."""
    assert _load(TRANSLATIONS_EN_PATH)


def test_translations_en_json_has_same_key_structure_as_strings_json() -> None:
    """Every leaf key path in strings.json has a matching entry in translations/en.json.

    Values may legitimately differ (strings.json can reference `[%key:...%]` common
    keys that translations/en.json expands to literal English text), but the key
    structure — the set of translatable strings — must match exactly.
    """
    strings_paths = _key_paths(_load(STRINGS_PATH))
    translations_paths = _key_paths(_load(TRANSLATIONS_EN_PATH))

    assert strings_paths == translations_paths


def test_config_flow_strings_cover_stories_4_and_6() -> None:
    """Story 4 (user step) and Story 6 (reauth step) fields/errors/aborts are present."""
    config = _load(STRINGS_PATH)["config"]
    assert set(config["step"]["user"]["data"]) == {"url", "api_key"}
    assert set(config["step"]["reauth_confirm"]["data"]) == {"api_key"}
    assert set(config["error"]) == {"cannot_connect", "invalid_auth", "unknown"}
    assert set(config["abort"]) == {"already_configured", "reauth_successful"}


def test_entity_strings_cover_status_sensor_from_story_8() -> None:
    """The status sensor's (Story 8) ENUM state values are all translatable."""
    from custom_components.delay_meter.const import STATUS_OPTIONS

    status_states = _load(STRINGS_PATH)["entity"]["sensor"]["status"]["state"]
    assert set(status_states) == set(STATUS_OPTIONS)
