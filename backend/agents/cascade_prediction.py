"""
NAZAR OS - Cascade Prediction Agent
Predicts secondary risks and cascading failures from a primary crisis.
PKT timezone (UTC+5).
"""

from typing import Any, Dict, List

def run_cascade_prediction(crisis: Dict[str, Any], city_state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate cascade risks and timeline projections for the primary crisis.

    Inputs:
        crisis: dict (CrisisHypothesis)
        city_state: dict (Current city resources and state)

    Returns:
        dict with risks, timeline_states, immediate_preemptive_action, and reasoning_trace.
    """
    location = crisis.get("location", "G-10")
    crisis_type = str(crisis.get("inferred_type", "urban_flood")).lower()
    severity = crisis.get("confidence", 0.70)
    timestamp = crisis.get("timestamp", "")

    # Deterministic hash of location + timestamp to drive unique metrics
    hash_val = abs(hash(location + timestamp))

    # 1. Congestion score scaled dynamically (scaled to 0.0 - 1.0)
    congestion_score = round(0.40 + (hash_val % 45) / 100.0, 2)
    congestion_score = min(max(congestion_score, 0.20), 0.99)

    # 2. Hospital Load
    # hospital_load = base 50% + random(-10..+20) + (severity * 0.3)
    load_delta = ((hash_val % 31) - 10) / 100.0  # -0.10 to +0.20
    hospital_load = round(0.50 + load_delta + (severity * 0.3), 2)
    hospital_load = min(max(hospital_load, 0.20), 0.99)

    # 3. Dynamic Cascade Risks based on crisis type and location
    available_risks = []
    
    if "flood" in crisis_type or "burst" in crisis_type:
        available_risks = [
            {
                "risk_name": "Hospital Overload",
                "trigger": f"flood injuries exceed capacity at {location}",
                "effect": f"PIMS hospital reaches {int(hospital_load * 100)}% occupancy due to admissions from {location}",
                "time_to_impact_min": 10 + (hash_val % 10),
                "probability": round(0.40 + (hash_val % 35) / 100.0, 2),
                "preemptive_action": f"Activate alternate care site at {location} community center",
            },
            {
                "risk_name": "Transformer Failure",
                "trigger": f"water exposure to {location} substation",
                "effect": f"Power outage affecting 15,000 residents in {location}",
                "time_to_impact_min": 15 + (hash_val % 20),
                "probability": round(0.30 + (hash_val % 40) / 100.0, 2),
                "preemptive_action": f"Dispatch utility team to inspect {location} substation",
            },
            {
                "risk_name": "Fuel Disruption",
                "trigger": f"road closures block fuel tankers near {location}",
                "effect": f"Fuel shortage at {location} service stations",
                "time_to_impact_min": 25 + (hash_val % 25),
                "probability": round(0.20 + (hash_val % 30) / 100.0, 2),
                "preemptive_action": f"Coordinate with fuel suppliers for alternative routes near {location}",
            }
        ]
    elif "heat" in crisis_type:
        available_risks = [
            {
                "risk_name": "Hospital Surge",
                "trigger": f"heat stroke cases spike in {location}",
                "effect": f"PIMS emergency room capacity reaches {int(hospital_load * 100)}% due to heat exhaustion in {location}",
                "time_to_impact_min": 12 + (hash_val % 10),
                "probability": round(0.45 + (hash_val % 30) / 100.0, 2),
                "preemptive_action": f"Establish cooling relief units in {location} Markaz",
            },
            {
                "risk_name": "Power Grid Failure",
                "trigger": f"high AC loads stress {location} substation",
                "effect": f"Blackout in {location} residential and commercial blocks due to transformer overheating",
                "time_to_impact_min": 18 + (hash_val % 15),
                "probability": round(0.35 + (hash_val % 35) / 100.0, 2),
                "preemptive_action": f"Deploy mobile backup generators to critical public infrastructure in {location}",
            },
            {
                "risk_name": "Water Shortage",
                "trigger": f"extreme consumption stresses {location} municipal pumps",
                "effect": f"Water pressure drops below vital levels across {location} residential blocks",
                "time_to_impact_min": 30 + (hash_val % 30),
                "probability": round(0.25 + (hash_val % 40) / 100.0, 2),
                "preemptive_action": f"Reroute civic water tankers to {location} central reservoirs",
            }
        ]
    elif "quake" in crisis_type or "earthquake" in crisis_type or "shake" in crisis_type:
        available_risks = [
            {
                "risk_name": "Building Collapse",
                "trigger": f"structural stress on older residential units in {location}",
                "effect": f"Building collapse in {location} trapping residents",
                "time_to_impact_min": 5 + (hash_val % 10),
                "probability": round(0.50 + (hash_val % 30) / 100.0, 2),
                "preemptive_action": f"Deploy heavy rescue and extraction teams to {location}",
            },
            {
                "risk_name": "Gas Leaks",
                "trigger": f"ruptured underground gas pipelines in {location}",
                "effect": f"High risk of secondary explosions across {location}",
                "time_to_impact_min": 15 + (hash_val % 15),
                "probability": round(0.40 + (hash_val % 30) / 100.0, 2),
                "preemptive_action": f"Shut off main gas valves leading to {location}",
            },
            {
                "risk_name": "Aftershocks",
                "trigger": f"seismic instability near {location}",
                "effect": f"Further damage to weakened structures in {location}",
                "time_to_impact_min": 30 + (hash_val % 30),
                "probability": round(0.60 + (hash_val % 20) / 100.0, 2),
                "preemptive_action": f"Establish open-air safe zones in {location} parks",
            },
            {
                "risk_name": "Road Blockages",
                "trigger": f"debris blocking main roads into {location}",
                "effect": f"Delayed emergency response to {location} by 30 mins",
                "time_to_impact_min": 10 + (hash_val % 15),
                "probability": round(0.45 + (hash_val % 25) / 100.0, 2),
                "preemptive_action": f"Dispatch debris-clearing heavy machinery to {location} access routes",
            }
        ]
    elif "fire" in crisis_type:
        available_risks = [
            {
                "risk_name": "Smoke Inhalation",
                "trigger": f"toxic smoke spreading across {location}",
                "effect": f"Mass respiratory distress in {location} requiring oxygen support",
                "time_to_impact_min": 10 + (hash_val % 10),
                "probability": round(0.60 + (hash_val % 30) / 100.0, 2),
                "preemptive_action": f"Issue shelter-in-place and seal-windows order for {location}",
            },
            {
                "risk_name": "Evacuation Routes Blocked",
                "trigger": f"fire spreading to main exits in {location}",
                "effect": f"Residents trapped in {location} commercial sector",
                "time_to_impact_min": 15 + (hash_val % 15),
                "probability": round(0.45 + (hash_val % 30) / 100.0, 2),
                "preemptive_action": f"Secure secondary evacuation corridors from {location}",
            },
            {
                "risk_name": "Explosion Risk",
                "trigger": f"fire reaching chemical/fuel storage in {location}",
                "effect": f"Massive secondary explosion leveling {location} blocks",
                "time_to_impact_min": 25 + (hash_val % 20),
                "probability": round(0.35 + (hash_val % 40) / 100.0, 2),
                "preemptive_action": f"Evacuate 500m radius around {location} storage facilities",
            }
        ]
    else:
        available_risks = [
            {
                "risk_name": "Intersections Blocked",
                "trigger": f"severe congestion at main roundabouts of {location}",
                "effect": f"Response delay exceeding 20 minutes for emergency responders traveling to {location}",
                "time_to_impact_min": 8 + (hash_val % 8),
                "probability": round(0.50 + (hash_val % 30) / 100.0, 2),
                "preemptive_action": f"Position extra traffic wardens near main {location} entry roads",
            },
            {
                "risk_name": "Public Panic Escalation",
                "trigger": f"rapid social media mention velocity for {location} alert",
                "effect": f"Local mobile communication carrier overload around {location} area",
                "time_to_impact_min": 15 + (hash_val % 15),
                "probability": round(0.40 + (hash_val % 40) / 100.0, 2),
                "preemptive_action": f"Broadcast public reassurance and real-time updates via official channels for {location}",
            }
        ]

    # ─── Groq API Integration with robust fallback ───
    import time
    time.sleep(0.3)
    prompt = f"""You predict cascading risks for crisis: {crisis_type}, location: {location}, severity: {severity}. 
Output JSON: {{"risks": [{{"risk_name": "string", "trigger": "string", "effect": "string", "time_to_impact_min": int, "probability": float, "preemptive_action": "string"}}]}}"""
    try:
        from groq_client import GroqClient
        groq_client = GroqClient()
        res = groq_client.structured_call(prompt)
        if res and isinstance(res, dict) and "risks" in res:
            groq_risks = res["risks"]
            if isinstance(groq_risks, list) and len(groq_risks) > 0:
                available_risks = groq_risks
    except Exception as g_err:
        print(f"Cascade Prediction Groq error, falling back: {g_err}")

    # Select 1 to 3 risks dynamically based on hash
    num_risks = (hash_val % len(available_risks)) + 1
    risks = []
    for r in available_risks[:num_risks]:
        risk_copy = dict(r)
        risk_copy["name"] = r["risk_name"]
        risk_copy["time"] = f"T+{r['time_to_impact_min']}min"
        risks.append(risk_copy)

    # Sort risks by time to impact (ascending) to guarantee deterministic immediate action selection
    risks.sort(key=lambda x: x["time_to_impact_min"])

    # 4. Define dynamic timeline projections
    loc_slug = location.replace("-", "").replace(" ", "_").lower()
    
    # We output both loc_slug and congestion_G10 for backward compatibility
    timeline_states: Dict[str, Dict[str, Any]] = {
        "T+10": {
            f"congestion_{loc_slug}": congestion_score,
            "congestion_G10": congestion_score,
            "hospital_PIMS_load": hospital_load,
            "cascade_risks_active": len(risks),
        },
        "T+30": {
            f"congestion_{loc_slug}": round(congestion_score * 0.7, 2),
            "congestion_G10": round(congestion_score * 0.7, 2),
            "hospital_PIMS_load": min(round(hospital_load * 1.1, 2), 0.99),
            "cascade_risks_active": max(len(risks) - 1, 0),
        },
        "T+60": {
            f"congestion_{loc_slug}": round(congestion_score * 0.3, 2),
            "congestion_G10": round(congestion_score * 0.3, 2),
            "hospital_PIMS_load": max(round(hospital_load * 0.8, 2), 0.20),
            "cascade_risks_active": 0,
        },
    }

    # 5. Choose immediate action: Choose risk with probability > 0.4
    eligible = [r for r in risks if r["probability"] > 0.4]
    if eligible:
        chosen = eligible[0]
        immediate_action = chosen["preemptive_action"]
        action_reason = (
            f"Selected '{chosen['risk_name']}' (time={chosen['time_to_impact_min']}min, prob={chosen['probability']}) "
            "as the most urgent cascade risk with >40% probability."
        )
    else:
        immediate_action = f"Establish general safety corridors in {location}"
        action_reason = "No high probability cascade risk found; established baseline safety corridors."

    # 6. Reasoning trace
    reasoning_trace = (
        f"Analyzed {len(risks)} dynamic cascade risk paths for {location} ({crisis_type}).\n"
        f"{action_reason}\n"
        f"Projections computed deterministically: T+10 Congestion={congestion_score}, Hospital Load={hospital_load}."
    )

    return {
        "risks": risks,
        "timeline_states": timeline_states,
        "immediate_preemptive_action": immediate_action,
        "reasoning_trace": reasoning_trace,
    }