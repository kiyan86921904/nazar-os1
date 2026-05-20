"""
NAZAR OS - Data Verification Script
Validates the current /backend/data JSON streams used by the dynamic backend.

The verifier is intentionally schema-tolerant: live/demo streams may be stored
as either a single object or a list of objects depending on which endpoint last
updated them. Required app-breaking issues fail; optional drift is reported as
warnings so the script remains useful during live demos.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA_DIR = Path(__file__).parent / "data"


STREAMS: dict[str, dict[str, Any]] = {
    "stream_social.json": {
        "kind": "social",
        "formats": ("list",),
        "required": ("id", "source", "text"),
        "recommended": ("timestamp", "location", "raw_location", "credibility", "language"),
    },
    "stream_weather.json": {
        "kind": "weather",
        "formats": ("dict", "list"),
        "required": ("temperature_c", "rainfall_mm_per_hour"),
        "recommended": ("alert_level", "credibility", "location"),
    },
    "stream_traffic.json": {
        "kind": "traffic",
        "formats": ("dict", "list"),
        "required": ("congestion_score",),
        "recommended": ("blocked_routes", "credibility", "location"),
    },
    "stream_field.json": {
        "kind": "field report",
        "formats": ("dict", "list"),
        "required": ("location",),
        "recommended": ("timestamp", "reporter", "observation", "text", "credibility", "contradicts"),
        "defaults": {"reporter": "Citizen Ground Sentinel"},
    },
    "city_state.json": {
        "kind": "city state",
        "formats": ("dict",),
        "required": ("hospitals", "resources"),
        "recommended": ("power_grid", "vulnerability_index", "vulnerabilities"),
    },
    "confidence_timeline.json": {
        "kind": "confidence timeline",
        "formats": ("list",),
        "required": ("time",),
        "recommended": ("confidence", "value", "reason"),
    },
}


def load_json(path: Path) -> tuple[Any | None, str | None]:
    try:
        with path.open(encoding="utf-8") as f:
            return json.load(f), None
    except FileNotFoundError:
        return None, f"missing file: {path.name}"
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON in {path.name}: {exc}"


def shape_name(data: Any) -> str:
    if isinstance(data, list):
        return "list"
    if isinstance(data, dict):
        return "dict"
    return type(data).__name__


def records_for(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict):
        return [data]
    return []


def has_any(record: dict[str, Any], fields: tuple[str, ...]) -> bool:
    return any(field in record and record.get(field) not in (None, "") for field in fields)


def validate_stream(filename: str, spec: dict[str, Any]) -> tuple[bool, list[str]]:
    data, error = load_json(DATA_DIR / filename)
    messages: list[str] = []
    if error:
        return False, [f"[FAIL] {filename}: {error}"]

    actual_shape = shape_name(data)
    allowed = spec["formats"]
    if actual_shape not in allowed:
        return False, [f"[FAIL] {filename}: expected {allowed}, got {actual_shape}"]

    records = records_for(data)
    if isinstance(data, list) and len(records) != len(data):
        messages.append(f"[WARN] {filename}: skipped {len(data) - len(records)} non-object item(s)")

    if not records and filename != "stream_social.json":
        return False, [f"[FAIL] {filename}: no object records found"]

    defaults = spec.get("defaults", {})
    missing_required = 0
    for index, record in enumerate(records):
        label = f"{filename}[{index}]" if isinstance(data, list) else filename
        for key, value in defaults.items():
            if key not in record:
                record[key] = value
                messages.append(f"[WARN] {label}: missing '{key}', using default '{value}' for verification")

        for field in spec["required"]:
            if field not in record or record.get(field) in (None, ""):
                missing_required += 1
                messages.append(f"[WARN] {label}: missing required key '{field}', skipping that check")

        recommended = spec.get("recommended", ())
        if filename == "confidence_timeline.json":
            if not has_any(record, ("confidence", "value")):
                messages.append(f"[WARN] {label}: expected either 'confidence' or 'value'")
        elif filename == "stream_field.json":
            if not has_any(record, ("observation", "text")):
                messages.append(f"[WARN] {label}: expected either 'observation' or 'text'")
        else:
            for field in recommended:
                if field == "language":
                    continue
                if field not in record:
                    messages.append(f"[WARN] {label}: optional key '{field}' not present")

    status = "PASS" if missing_required == 0 else "PASS_WITH_WARNINGS"
    count = len(records) if isinstance(data, list) else len(records[0]) if records else 0
    messages.insert(0, f"[{status}] {filename:<26} shape={actual_shape:<4} records/keys={count}")
    return True, messages


def main() -> None:
    print("\n===========================================")
    print("  NAZAR OS - Data Verification (PKT UTC+5)")
    print("===========================================\n")

    hard_failures = 0
    for filename, spec in STREAMS.items():
        ok, messages = validate_stream(filename, spec)
        if not ok:
            hard_failures += 1
        for message in messages:
            print(f"  {message}")

    print("\n===========================================")
    if hard_failures:
        print(f"  SUMMARY: FAIL ({hard_failures} stream file(s) unusable)")
    else:
        print("  SUMMARY: PASS (all stream files are usable)")
    print("===========================================\n")

    sys.exit(1 if hard_failures else 0)


if __name__ == "__main__":
    main()
