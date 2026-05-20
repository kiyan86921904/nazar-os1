"""
NAZAR OS - Dynamic Geographic Verification Suite

Checks that the current backend agents stay location-aware across signal fusion,
cascade prediction, resource arbitration, ethics, and learning outputs.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from agents.cascade_prediction import run_cascade_prediction
from agents.ethics_fairness import run_ethics_audit
from agents.post_incident_learning import run_post_incident_learning
from agents.resource_arbitration import run_resource_arbitration
from agents.signal_fusion import run_signal_fusion
from location_extractor import extract_location_from_text

TEST_DATA_DIR = BASE_DIR / "data_test_temp"


def slug(location: str) -> str:
    return location.replace("-", "").replace(" ", "")


def timeline_slug(location: str) -> str:
    return location.replace("-", "").replace(" ", "_").lower()


def warn(message: str) -> None:
    print(f"  [WARN] {message}")


def setup_test_environment(location: str) -> None:
    if TEST_DATA_DIR.exists():
        shutil.rmtree(TEST_DATA_DIR)
    TEST_DATA_DIR.mkdir()

    social_posts = [
        {
            "id": "soc_test_01",
            "source": "social",
            "text": f"ALERT: Severe flooding and blocked streets in {location} after heavy rain.",
            "location": f"{location}, Islamabad",
            "raw_location": f"{location}, Islamabad",
            "timestamp": "2026-05-18T23:00:00+05:00",
            "credibility": 0.86,
        },
        {
            "id": "soc_test_02",
            "source": "social",
            "text": f"Water main burst reported near the main boulevard of {location}.",
            "location": f"{location}, Islamabad",
            "raw_location": f"{location}, Islamabad",
            "timestamp": "2026-05-18T23:01:00+05:00",
            "credibility": 0.82,
            "contradicts": "urban_flood",
        },
    ]
    (TEST_DATA_DIR / "stream_social.json").write_text(json.dumps(social_posts, indent=2), encoding="utf-8")

    weather = [{
        "id": "weather_test",
        "temperature_c": 31.5,
        "rainfall_mm_per_hour": 15.2,
        "alert_level": "orange",
        "location": f"{location}, Islamabad",
        "credibility": 0.95,
    }]
    (TEST_DATA_DIR / "stream_weather.json").write_text(json.dumps(weather, indent=2), encoding="utf-8")

    traffic = [{
        "id": "traffic_test",
        "congestion_score": 0.81,
        "blocked_routes": [f"{location} boulevard"],
        "location": f"{location}, Islamabad",
        "credibility": 0.85,
    }]
    (TEST_DATA_DIR / "stream_traffic.json").write_text(json.dumps(traffic, indent=2), encoding="utf-8")

    field = {
        "id": "field_test",
        "reporter": "citizen_report_01",
        "source": "field_report",
        "observation": f"Ground observation confirmation in {location}.",
        "text": f"Ground observation confirmation in {location}.",
        "location": f"{location}/2",
        "timestamp": "2026-05-18T23:02:00+05:00",
        "credibility": 0.95,
    }
    (TEST_DATA_DIR / "stream_field.json").write_text(json.dumps(field, indent=2), encoding="utf-8")

    city_state = {
        "hospitals": {"PIMS": {"capacity_pct": 75}, "PMC": {"capacity_pct": 45}},
        "resources": {"rescue_boats": 5, "ambulances": 5, "police_units": 5, "field_teams": 5},
        "vulnerability_index": {"Blue Area": 0.44, "F-7": 0.82, "Faizabad": 0.39},
        "vulnerabilities": {
            "Blue Area": {"elderly_fraction": 0.44},
            "F-7": {"elderly_fraction": 0.82},
            "Faizabad": {"elderly_fraction": 0.39},
        },
    }
    (TEST_DATA_DIR / "city_state.json").write_text(json.dumps(city_state, indent=2), encoding="utf-8")


def teardown_test_environment() -> None:
    if TEST_DATA_DIR.exists():
        shutil.rmtree(TEST_DATA_DIR)


def location_in_learning_payload(learning: dict[str, Any], location: str) -> bool:
    payload = json.dumps(learning, ensure_ascii=False)
    return location in payload


def run_tests() -> None:
    print("=" * 78)
    print("               NAZAR OS DYNAMIC GEOGRAPHIC OVERHAUL TESTS")
    print("=" * 78)

    test_locations = ["Blue Area", "F-7", "Faizabad"]
    failures: list[str] = []

    for index, location in enumerate(test_locations, 1):
        print(f"\n--- TEST CASE {index}: Dynamic incident at '{location}' ---")
        setup_test_environment(location)
        try:
            extracted = extract_location_from_text(f"Urgent reports from {location} sector.")
            if extracted != location:
                raise AssertionError(f"Location extraction mismatch: expected '{location}', got '{extracted}'")
            print(f"  [PASS] Location extractor resolved '{location}'")

            fusion = run_signal_fusion(str(TEST_DATA_DIR))
            hypotheses = fusion.get("hypotheses", [])
            if not hypotheses:
                raise AssertionError("Signal fusion produced no hypotheses")
            primary = hypotheses[0]
            resolved = primary.get("location")
            if resolved != location:
                raise AssertionError(f"Signal fusion location mismatch: expected '{location}', got '{resolved}'")
            print(f"  [PASS] Signal fusion grouped streams under '{resolved}'")

            city_state = json.loads((TEST_DATA_DIR / "city_state.json").read_text(encoding="utf-8"))
            cascade = run_cascade_prediction(primary, city_state)
            risks = cascade.get("risks", [])
            timeline = cascade.get("timeline_states", {})
            if not risks:
                raise AssertionError("Cascade prediction returned no risks")
            dynamic_key = f"congestion_{timeline_slug(location)}"
            if dynamic_key not in timeline.get("T+10", {}):
                raise AssertionError(f"Cascade timeline missing dynamic key '{dynamic_key}'")
            print(f"  [PASS] Cascade timeline contains '{dynamic_key}'")

            resources = city_state.get("resources", {})
            arbitration = run_resource_arbitration(hypotheses, resources, [])
            allocations = arbitration.get("allocations", {})
            if location not in allocations:
                raise AssertionError(f"Resource allocation missing target sector '{location}'")
            print(f"  [PASS] Resource arbitration allocated assets to '{location}'")

            ethics = run_ethics_audit(allocations, city_state, location=location)
            conditions = ethics.get("conditions", [])
            if not isinstance(conditions, list):
                warn("Ethics conditions were not a list; treating as empty for verification")
                conditions = []

            expected_condition = f"minimum_2_ambulances_{slug(location)}"
            vulnerability = city_state["vulnerabilities"][location]["elderly_fraction"]
            if vulnerability > 0.30:
                if expected_condition not in conditions:
                    raise AssertionError(
                        f"Expected ethics condition '{expected_condition}' for vulnerability {vulnerability}, "
                        f"got {conditions}"
                    )
                print(f"  [PASS] Ethics mandated '{expected_condition}'")
            else:
                print(f"  [PASS] Ethics returned verdict '{ethics.get('overall_verdict')}'")

            learning = run_post_incident_learning(
                incident_id=f"TEST-{slug(location)}-001",
                original_classification="urban_flood",
                final_classification="water_main_burst",
                confidence_timeline=[],
                time_to_correct_seconds=300,
                location=location,
            )
            policy = str(learning.get("policy_recommendation", ""))
            if location in policy:
                print(f"  [PASS] Policy recommendation is sector-grounded for '{location}'")
            elif location_in_learning_payload(learning, location):
                warn(
                    f"Policy recommendation did not include '{location}' after LLM rewrite, "
                    "but the learning payload remains sector-grounded"
                )
            else:
                raise AssertionError(
                    f"Learning output lost sector grounding. Expected '{location}' in policy or related learning fields; "
                    f"policy={policy!r}"
                )

            print(f"--> Sector case '{location}': SUCCESS")
        except Exception as exc:
            failures.append(f"{location}: {exc}")
            print(f"  [FAIL] {exc}")
        finally:
            teardown_test_environment()

    print("\n" + "=" * 78)
    if failures:
        print("                 SOME GEOGRAPHIC OVERHAUL CHECKS FAILED")
        for failure in failures:
            print(f"  - {failure}")
        print("=" * 78)
        sys.exit(1)

    print("                 ALL GEOGRAPHIC OVERHAUL TESTS PASSED")
    print("=" * 78)
    sys.exit(0)


if __name__ == "__main__":
    run_tests()
