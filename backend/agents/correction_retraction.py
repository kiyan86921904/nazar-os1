"""
NAZAR OS - Correction & Retraction Agent
Handles high-credibility field reports that contradict the primary crisis hypothesis.
PKT timezone (UTC+5).
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger("nazar-os-correction")


def _get_pkt_now() -> str:
    """Returns current timestamp in PKT (UTC+5) formatted string."""
    pkt_zone = timezone(timedelta(hours=5))
    return datetime.now(pkt_zone).isoformat()


def check_contradiction(hypothesis: Dict[str, Any], report: Dict[str, Any]) -> bool:
    """
    Verifies if a citizen field report's observation contradicts the active hypothesis.
    """
    inferred = str(hypothesis.get("inferred_type", "")).lower()
    contradicts = report.get("contradicts")
    
    if contradicts and str(contradicts).lower() == inferred:
        return True
        
    obs = str(report.get("observation", "")).lower()
    if inferred == "urban_flood" and ("burst" in obs or "rupture" in obs or "pipe" in obs):
        return True
        
    return False


def _build_retraction_data(original_hypothesis: Dict[str, Any], field_report: Dict[str, Any], now: str) -> Dict[str, Any]:
    """Constructs the retraction metadata and alert retraction messages."""
    crisis_id = original_hypothesis.get("crisis_id", "unknown")
    obs = field_report.get("observation", "")
    reporter = field_report.get("reporter", "Citizen Ground Sentinel")
    return {
        "alert_id": f"RET-{original_hypothesis.get('crisis_id', 'unknown')}",
        "retracted_at": now,
        "reason": f"Field report from {reporter} confirms {obs}.",
        "correction_message": "URGENT CORRECTION: G-10 water accumulation confirmed as water main burst. Flash flood warning retracted."
    }


def _build_reassigned_resources(current_allocation: Dict[str, Any]) -> Dict[str, Any]:
    """Performs the rapid asset pivot, redirecting search/rescue to municipal tools."""
    reassigned = current_allocation.copy()
    reassigned["rescue_boats"] = 0
    reassigned["water_tankers"] = 2
    reassigned["police_units"] = max(1, reassigned.get("police_units", 2) - 1)
    return reassigned


def _build_audit_log(
    original_hypothesis: Dict[str, Any],
    field_report: Dict[str, Any],
    new_confidence: float,
    reclassified_type: str,
    now: str
) -> Dict[str, Any]:
    """Generates a structured system audit entry for the reclassification."""
    return {
        "timestamp": now,
        "action": "CORRECTION",
        "original_classification": original_hypothesis.get("inferred_type"),
        "new_classification": reclassified_type,
        "confidence_before": original_hypothesis.get("confidence"),
        "confidence_after": new_confidence,
        "trigger": field_report.get("observation"),
        "resources_reassigned": f"Removed boats, added tankers, reduced police. Location: {field_report.get('location')}"
    }


def _build_stakeholder_messages(
    retraction: Dict[str, Any],
    field_report: Dict[str, Any],
    new_confidence: float,
    original_hypothesis: Dict[str, Any]
) -> Dict[str, Any]:
    """Builds sector-specific stakeholder notifications."""
    loc = field_report.get("location", "G-10/3")
    reporter = field_report.get("reporter", "Citizen Ground Sentinel")
    conf_before = original_hypothesis.get("confidence")
    return {
        "public": retraction["correction_message"],
        "emergency_services": "DE-ESCALATE flood protocols for G-10. Redirect rescue assets. New focus: Water main rupture management.",
        "hospitals": "No surge of flood casualties expected. Resume standard operational protocols.",
        "utility_company": f"URGENT: Water main burst confirmed at {loc}. Substation risk cleared. Repair crew required.",
        "transport_authority": f"Sector G-10/1 cleared for traffic. G-10/3 remains restricted for infrastructure repair. Update route maps.",
        "command_center": f"Hypothesis corrected via {reporter} report. Confidence collapsed from {conf_before} to {new_confidence}."
    }


def _build_reasoning_trace(
    field_report_triggered: bool,
    field_report: Dict[str, Any],
    original_hypothesis: Dict[str, Any]
) -> str:
    """Generates the reasoning trace string explaining the pivot logic."""
    reporter = field_report.get("reporter", "Citizen Ground Sentinel")
    obs = field_report.get("observation", "")
    trigger_type = "citizen field report" if field_report_triggered else "static field report"
    return (
        f"Correction triggered by high-credibility {trigger_type} from {reporter}. "
        f"Observation '{obs}' directly contradicts the 'urban_flood' hypothesis. "
        f"Immediate confidence crash (0.09) and resource pivot initiated to address infrastructure failure efficiently."
    )


def run_correction(
    original_hypothesis: Dict[str, Any],
    field_report: Dict[str, Any],
    current_allocation: Dict[str, Any],
    unprocessed_reports: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Corrects a crisis classification and reassigns resources based on a contradicting field report.
    """
    now = _get_pkt_now()
    
    # 1. Check unprocessed queue for contradiction
    active_report = field_report
    triggered_by_citizen = False
    
    if unprocessed_reports:
        for r in unprocessed_reports:
            if not r.get("processed", False) and check_contradiction(original_hypothesis, r):
                active_report = r
                r["processed"] = True
                triggered_by_citizen = True
                logger.info(f"Citizen field report {r['id']} successfully matched as the correction trigger.")
                break
                
    # 2. Confidence Crash & Reclassification details
    new_confidence = 0.09
    reclassified_type = "water_main_burst"
    
    # 3. Modular compilation using helper functions
    retraction = _build_retraction_data(original_hypothesis, active_report, now)
    reassigned_resources = _build_reassigned_resources(current_allocation)
    audit = _build_audit_log(original_hypothesis, active_report, new_confidence, reclassified_type, now)
    stakeholders = _build_stakeholder_messages(retraction, active_report, new_confidence, original_hypothesis)
    reasoning = _build_reasoning_trace(triggered_by_citizen, active_report, original_hypothesis)
    
    return {
        "new_confidence": new_confidence,
        "reclassified_type": reclassified_type,
        "retraction": retraction,
        "reassigned_resources": reassigned_resources,
        "audit_log": audit,
        "stakeholder_messages": stakeholders,
        "reasoning_trace": reasoning,
        "field_report_triggered": triggered_by_citizen,
        "vision_confidence": active_report.get("vision_confidence")
    }
