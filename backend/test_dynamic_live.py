"""
NAZAR OS - Dynamic Live Verification Matrix

Simulates two distinct incident cycles with the production agent modules and
verifies that ethics conditions, cascade metrics, and learning outputs remain
location-specific.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from agents.cascade_prediction import run_cascade_prediction
from agents.ethics_fairness import run_ethics_audit
from agents.post_incident_learning import run_post_incident_learning
from agents.signal_fusion import build_hypothesis

PKT = timezone(timedelta(hours=5))


def condition_slug(location: str) -> str:
    return location.replace("-", "").replace(" ", "")


def timeline_slug(location: str) -> str:
    return location.replace("-", "").replace(" ", "_").lower()


def as_dict(value: Any) -> dict[str, Any]:
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if hasattr(value, "dict"):
        return value.dict()
    if hasattr(value, "__dict__"):
        return dict(value.__dict__)
    return dict(value)


def run_cycle(
    *,
    location: str,
    crisis_texts: list[str],
    credibilities: dict[str, float],
    city_state: dict[str, Any],
    allocation: dict[str, Any],
    incident_id: str,
    original_classification: str,
    final_classification: str,
    time_to_correct_seconds: int,
) -> dict[str, Any]:
    now = datetime.now(PKT)
    signals = []
    for index, text in enumerate(crisis_texts, 1):
        source = "weather" if index == len(crisis_texts) else "social"
        signals.append({
            "id": f"sig_{condition_slug(location).lower()}_{index}",
            "source": source,
            "text": text,
            "location": location,
            "raw_location": location,
            "timestamp": (now - timedelta(minutes=index - 1)).isoformat(),
        })

    hyp, _ = build_hypothesis(location, signals, credibilities, now)
    hyp_dict = as_dict(hyp)

    cascade = run_cascade_prediction(hyp_dict, city_state)
    ethics = run_ethics_audit(allocation, city_state, location=location)
    timeline = [{"time": "T-10", "confidence": 0.86}, {"time": "T+0", "confidence": 0.18}]
    learning = run_post_incident_learning(
        incident_id=incident_id,
        original_classification=original_classification,
        final_classification=final_classification,
        confidence_timeline=timeline,
        time_to_correct_seconds=time_to_correct_seconds,
        location=location,
        confidence_delta=0.68,
    )

    dynamic_key = f"congestion_{timeline_slug(location)}"
    t10 = cascade.get("timeline_states", {}).get("T+10", {})
    if dynamic_key not in t10:
        print(f"  [WARN] {location}: cascade missing '{dynamic_key}', available keys={list(t10.keys())}")

    conditions = ethics.get("conditions", [])
    if not isinstance(conditions, list):
        print(f"  [WARN] {location}: ethics conditions not list; got {type(conditions).__name__}")
        conditions = []

    return {
        "location": location,
        "expected_condition": f"minimum_2_ambulances_{condition_slug(location)}",
        "confidence": hyp_dict.get("confidence"),
        "congestion_t10": t10.get(dynamic_key),
        "hospital_load": t10.get("hospital_PIMS_load"),
        "first_risk": (cascade.get("risks") or [{}])[0].get("risk_name"),
        "verdict": ethics.get("overall_verdict"),
        "mandated_conditions": conditions,
        "policy_recommendation": learning.get("policy_recommendation", ""),
        "learning_payload": learning,
    }


def run_cycle_1() -> dict[str, Any]:
    return run_cycle(
        location="Faizabad",
        crisis_texts=[
            "Huge water accumulation in Faizabad, road blocked!",
            "Avoid Faizabad, flash flood is flooding the underpass!",
            "Heavy rain in Faizabad and nearby Islamabad sectors.",
        ],
        credibilities={
            "sig_faizabad_1": 0.85,
            "sig_faizabad_2": 0.90,
            "sig_faizabad_3": 1.00,
        },
        city_state={
            "vulnerabilities": {"Faizabad": {"elderly_fraction": 0.35}},
            "vulnerability_index": {"Faizabad": 0.35},
            "hospitals": {"PIMS": {"capacity_pct": 70}, "PMC": {"capacity_pct": 35}},
        },
        allocation={"Faizabad": {"ambulances": 2, "drainage_crews": 3}},
        incident_id="FAIZ-001",
        original_classification="urban_flood",
        final_classification="water_main_burst",
        time_to_correct_seconds=240,
    )


def run_cycle_2() -> dict[str, Any]:
    return run_cycle(
        location="F-7",
        crisis_texts=[
            "Extreme heat in F-7 sector, power went out!",
            "Heatwave in F-7 is unbearable. Substation is smoking!",
            "Extreme heat warning for F-7.",
        ],
        credibilities={
            "sig_f7_1": 0.80,
            "sig_f7_2": 0.88,
            "sig_f7_3": 1.00,
        },
        city_state={
            "vulnerabilities": {"F-7": {"elderly_fraction": 0.82}},
            "vulnerability_index": {"F-7": 0.82},
            "hospitals": {"PIMS": {"capacity_pct": 55}, "PMC": {"capacity_pct": 50}},
        },
        allocation={"F-7": {"ambulances": 1, "cooling_centers": 2}},
        incident_id="F7-001",
        original_classification="heatwave",
        final_classification="infrastructure_failure",
        time_to_correct_seconds=420,
    )


def condition_contains_location(condition: str, location: str) -> bool:
    return condition_slug(location) in condition


def print_comparison_matrix(c1: dict[str, Any], c2: dict[str, Any]) -> bool:
    print("=" * 96)
    print("                         NAZAR OS DYNAMIC VERIFICATION MATRIX")
    print("=" * 96)
    print(f"{'METRIC':<25} | {'CYCLE 1 (Faizabad)':<31} | {'CYCLE 2 (F-7)':<31}")
    print("-" * 96)
    rows = [
        ("Location", c1["location"], c2["location"]),
        ("Signal Confidence", c1["confidence"], c2["confidence"]),
        ("T+10 Congestion", c1["congestion_t10"], c2["congestion_t10"]),
        ("Hospital PIMS Load", c1["hospital_load"], c2["hospital_load"]),
        ("Primary Cascade Risk", c1["first_risk"], c2["first_risk"]),
        ("Ethics Verdict", c1["verdict"], c2["verdict"]),
        ("Mandated Conditions", c1["mandated_conditions"], c2["mandated_conditions"]),
        ("Expected Condition", c1["expected_condition"], c2["expected_condition"]),
        ("Policy Recommendation", str(c1["policy_recommendation"])[:28] + "...", str(c2["policy_recommendation"])[:28] + "..."),
    ]
    for label, left, right in rows:
        print(f"{label:<25} | {str(left):<31} | {str(right):<31}")
    print("=" * 96)

    failures: list[str] = []

    if c1["location"] == c2["location"]:
        failures.append("incident locations are not unique")

    c1_conditions = set(map(str, c1["mandated_conditions"]))
    c2_conditions = set(map(str, c2["mandated_conditions"]))
    if not c1_conditions:
        failures.append("cycle 1 produced no mandated ethics conditions")
    if not c2_conditions:
        failures.append("cycle 2 produced no mandated ethics conditions")
    if c1_conditions == c2_conditions:
        failures.append(f"ethics conditions are duplicated: {sorted(c1_conditions)}")

    for cycle_name, cycle in (("cycle 1", c1), ("cycle 2", c2)):
        expected = cycle["expected_condition"]
        conditions = list(map(str, cycle["mandated_conditions"]))
        if expected not in conditions:
            failures.append(f"{cycle_name} missing expected condition '{expected}', got {conditions}")
        if not any(condition_contains_location(cond, cycle["location"]) for cond in conditions):
            failures.append(f"{cycle_name} conditions do not include location slug for {cycle['location']}: {conditions}")

    if "F7" in " ".join(c1_conditions):
        failures.append("Faizabad conditions incorrectly reference F-7")
    if "Faizabad" in " ".join(c2_conditions):
        failures.append("F-7 conditions incorrectly reference Faizabad")

    if c1["policy_recommendation"] == c2["policy_recommendation"]:
        failures.append("policy recommendations are duplicated")

    if failures:
        print("\nVERIFICATION FAILURE:")
        for failure in failures:
            print(f"  - {failure}")
        return False

    print("\nVERIFICATION SUCCESS: dynamic incidents generated unique location-specific ethics conditions.")
    return True


if __name__ == "__main__":
    print("Simulating Cycle 1...")
    result_1 = run_cycle_1()
    print("Simulating Cycle 2...")
    result_2 = run_cycle_2()
    ok = print_comparison_matrix(result_1, result_2)
    sys.exit(0 if ok else 1)
