import json
import os

scenarios = [
    {"id": 1, "type": "urban_flood", "loc": "G-10", "name": "Urban Flood G-10"},
    {"id": 2, "type": "heatwave", "loc": "F-7", "name": "Heatwave F-7"},
    {"id": 3, "type": "earthquake", "loc": "I-8", "name": "Earthquake I-8"},
    {"id": 4, "type": "water_main_burst", "loc": "Blue Area", "name": "Water Main Burst Blue Area"},
    {"id": 5, "type": "landslide", "loc": "Faizabad", "name": "Landslide Faizabad"},
    {"id": 6, "type": "fire", "loc": "H-9", "name": "Industrial Fire H-9"},
    {"id": 7, "type": "power_outage", "loc": "E-7", "name": "Grid Collapse E-7"},
    {"id": 8, "type": "gas_leak", "loc": "D-12", "name": "Gas Leak D-12"},
    {"id": 9, "type": "traffic_accident", "loc": "Rawalpindi", "name": "Mass Collision Rawalpindi"}
]

for s in scenarios:
    data = {
        "scenario_id": s["id"],
        "name": s["name"],
        "crisis_type": s["type"],
        "location": s["loc"],
        "initial_confidence": 0.86,
        "signals": [
            {
                "id": f"soc_scen_{s['id']}",
                "source": "social",
                "text": f"Severe {s['type']} reported in {s['loc']}!",
                "credibility": 0.85,
                "timestamp": "T+0:30",
                "location": s["loc"]
            }
        ],
        "pipeline_output": {
            "incident_id": f"SCEN-{s['id']}-{s['loc'].replace(' ', '')}",
            "crisis_type": s["type"],
            "confidence": 0.86,
            "location": s["loc"],
            "resource_allocation": {
                "boats": 2 if "flood" in s["type"] else 0,
                "ambulances": 4,
                "police": 3,
                "field_teams": 2
            },
            "hypotheses": [],
            "devils_advocate": {
                "primary": {"confidence": 0.86},
                "alternatives": [],
                "verdict": "VERIFY_FIRST",
                "recommended_action": "VERIFY_FIRST",
                "reasoning_trace": "Standard traceback.",
                "agent_summary": "Devil's advocate verification required."
            },
            "council": {
                "positions": [],
                "vote_tally": {"deploy_count": 0, "verify_count": 4, "veto_present": False},
                "resolution": "ESCALATE_TO_HUMAN",
                "conditions": [],
                "escalation_trigger": "Verification needed",
                "debate_transcript": "Debate logs generated...",
                "reasoning_trace": "Council resolved."
            },
            "allocations": {
                "allocations": {},
                "resource_allocation": {"boats": 2, "ambulances": 4, "police": 3, "field_teams": 2},
                "priority_scores": {},
                "trade_off_statement": "Allocations standard.",
                "unmet_needs": [],
                "reasoning_trace": "Arbitration completed.",
                "agent_summary": f"Resources deployed to {s['loc']}."
            },
            "cascade": {
                "risks": [
                    {
                        "risk_name": f"{s['type']} Escalation",
                        "trigger": "Initial failure",
                        "effect": "Secondary collapse",
                        "time_to_impact_min": 15,
                        "probability": 0.6,
                        "preemptive_action": "Evacuate area",
                        "name": f"{s['type']} Escalation",
                        "time": "T+15min"
                    }
                ],
                "timeline_states": {},
                "immediate_preemptive_action": "Evacuate area",
                "reasoning_trace": "Cascade analysis complete."
            },
            "ethics": {
                "geographic_equity_status": "OK",
                "vulnerable_population_status": "OK",
                "hospital_equity_recommendation": "OK",
                "bias_check_result": "PASS",
                "overall_verdict": "APPROVED",
                "verdict": "APPROVED",
                "conditions": [],
                "checks": [
                    {"name": "Geographic Equity", "status": "PASS", "details": "Approved."},
                    {"name": "Vulnerable Population Protection", "status": "PASS", "details": "Approved."}
                ],
                "reasoning_trace": "Ethics audit pass.",
                "agent_summary": "Approved without bias."
            },
            "learning": {
                "learning_outcomes": [
                    {"finding": "Initial signals accurate.", "recommendation": "Maintain thresholds."}
                ],
                "policy_recommendation": f"Upgrade infrastructure in {s['loc']}.",
                "model_update": {"new_rule": "Adjust weights.", "weight_changes": {}}
            },
            "fusion_trace": "Complete.",
            "agent_summaries": {
                "signal_fusion": f"Signals confirmed in {s['loc']}.",
                "devils_advocate": "Verification required.",
                "resource_arbitration": "Resources assigned.",
                "public_alert": "Advisory staged.",
                "ethics": "Ethics approved."
            },
            "vote_tally": {"deploy": 0, "verify": 4, "veto": 0},
            "confidence_timeline": [
                {"time": "T+0:00", "value": 71, "reason": "Initial detection"},
                {"time": "T+5:00", "value": 86, "reason": "Confirmed"}
            ]
        }
    }
    
    with open(f"backend/demo_scenarios/scenario_{s['id']}.json", "w") as f:
        json.dump(data, f, indent=2)

print("Generated 9 scenarios.")
