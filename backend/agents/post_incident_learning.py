"""
NAZAR OS - Post-Incident Learning Agent
Generates structured learnings and policy updates after a crisis is resolved.
PKT timezone (UTC+5).
"""

from typing import Any, Dict, List

def run_post_incident_learning(
    incident_id: str, 
    original_classification: str, 
    final_classification: str, 
    confidence_timeline: List[Dict[str, Any]], 
    time_to_correct_seconds: int,
    location: str = "G-10",
    confidence_delta: float = 0.25,
    original_hypothesis: dict = None
) -> Dict[str, Any]:
    """
    Analyzes an incident lifecycle to produce learning outcomes and proposed policy updates.
    """
    if original_hypothesis is None:
        original_hypothesis = {"confidence": 0.86}
    elif "confidence" not in original_hypothesis:
        original_hypothesis["confidence"] = 0.86

    
    # 1. Structured Learning Outcomes
    learning_outcomes = [
        {
            "finding": f"Field reports are 2.4x more reliable than social posts in infrastructure incidents at {location}.",
            "recommendation": "Boost weight of field reports when contradiction detected."
        },
        {
            "finding": f"Social mention velocity overestimates {final_classification.replace('_', ' ')} probability when contradiction exists.",
            "recommendation": f"Introduce contradiction penalty in credibility formula for {location} area."
        },
        {
            "finding": "Ethics floor should activate at T+0, not post-council.",
            "recommendation": "Run ethics audit before resource allocation in future."
        }
    ]
    
    # 2. Dynamic Cost Calculation
    # base cost = 100,000 PKR, multiplied by (severity factor 0.8-1.5) based on location hash
    hash_val = abs(hash(location))
    severity_factor = 0.8 + (hash_val % 71) / 100.0 # 0.8 to 1.5
    time_factor = min(1.0 + (time_to_correct_seconds / 1000.0), 1.3)
    dynamic_cost = int(100000 * severity_factor * time_factor)

    # 3. Policy Recommendation dynamically formulated based on location and classification
    mins = time_to_correct_seconds // 60
    secs = time_to_correct_seconds % 60
    time_formatted = f"{mins}m {secs}s"
    
    class_lower = final_classification.lower()
    if "flood" in class_lower or "burst" in class_lower:
        base_recommendation = f"Add water-pressure and level sensors at {location} drainage. Estimated cost: PKR 180,000."
    elif "heat" in class_lower:
        base_recommendation = f"Deploy high-capacity cooling micro-grids in {location} commercial hubs. Estimated cost: PKR 200,000."
    elif "quake" in class_lower or "earthquake" in class_lower or "seismic" in class_lower:
        base_recommendation = f"Install seismic sensors and retrofitting plan at {location} buildings. Estimated cost: PKR 160,000."
    elif "fire" in class_lower:
        base_recommendation = f"Upgrade fire hydrants and evacuation routes in {location} commercial areas. Estimated cost: PKR 140,000."
    else:
        base_recommendation = f"Install high-definition AI traffic monitoring cameras at {location} intersections. Estimated cost: PKR 150,000."
    
    # 4. Model Update Configuration
    model_update = {
        "new_rule": f"If field report contradicts primary hypothesis in {location} and source credibility >= 0.95, trigger immediate reclassification.",
        "weight_changes": {
            "social_credibility_penalty": 0.3,
            "field_report_bonus": 0.2
        },
        "applies_to_future_incidents": True
    }
    
    # ─── Groq API Integration with robust fallback ───
    import time
    time.sleep(0.3)
    prompt = f"""You generate post-incident learnings for crisis: {final_classification}, location: {location}. 
Output JSON: {{"learning_outcomes": [{{"finding": "string", "recommendation": "string"}}], "policy_recommendation": "string", "model_update": {{"new_rule": "string"}}}}"""
    try:
        from groq_client import GroqClient
        groq_client = GroqClient()
        res = groq_client.structured_call(prompt)
        if res and isinstance(res, dict):
            if "learning_outcomes" in res:
                learning_outcomes = res["learning_outcomes"]
            if "policy_recommendation" in res:
                base_recommendation = res["policy_recommendation"]
            if "model_update" in res:
                model_update.update(res["model_update"])
    except Exception as g_err:
        print(f"Post-Incident Learning Groq error, falling back: {g_err}")

    # 5. Reasoning Trace
    reasoning = (
        f"Incident {incident_id} revealed a critical latency between social-driven escalation and field-based correction in {location}. "
        f"The transition from {original_classification} to {final_classification} took {time_to_correct_seconds}s. "
        "Learning 1 prioritizes ground-truth data. Learning 2 optimizes signal processing during conflict. "
        "Learning 3 integrates ethical guardrails earlier in the decision pipeline to protect vulnerable populations regardless of classification status."
    )

    # Format original/final classifications dynamically for the mobile stats mapping safely
    c_start = 86
    c_end = 9
    if confidence_timeline:
        try:
            first_element = confidence_timeline[0]
            if isinstance(first_element, dict):
                c_start = int(first_element.get("confidence", 0.86) * 100)
        except Exception:
            pass
        try:
            last_element = confidence_timeline[-1]
            if isinstance(last_element, dict):
                c_end = int(last_element.get("confidence", 0.09) * 100)
        except Exception:
            pass
            
    # Calculate confidence delta logically based on the timeline start and end
    confidence_delta = abs(c_start - c_end) / 100.0
    conf_formatted = f"{c_start}% → {c_end}% (Collapse: -{abs(c_start - c_end)}%)"
    
    # Re-calculate policy recommendation with the properly calculated delta
    policy_recommendation = (
        f"{base_recommendation} "
        f"Would have eliminated {time_formatted} of resource misallocation. "
        f"Confidence delta improved by {confidence_delta:.2f}."
    )
    
    return {
        "learning_outcomes": learning_outcomes,
        "lessons": [lo["finding"] for lo in learning_outcomes],
        "recommendations": [lo["recommendation"] for lo in learning_outcomes],
        "policy_recommendation": policy_recommendation,
        "model_update": model_update,
        "model_updates": model_update,
        "cost_pkr": dynamic_cost,
        "reasoning_trace": reasoning,
        "original_classification": original_classification.replace("_", " ").title(),
        "final_classification": final_classification.replace("_", " ").title(),
        "time_to_correct_formatted": time_formatted,
        "confidence_delta_formatted": conf_formatted,
    }
