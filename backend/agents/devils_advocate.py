"""
NAZAR OS - Devil's Advocate Agent
Challenges a primary CrisisHypothesis by generating and scoring alternative explanations.
PKT timezone (UTC+5).
"""

import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from models.models import AlternativeHypothesis, CrisisType


# ─── Alternative Libraries ────────────────────────────────────────────────────

def _alternatives_for_flood(contradiction_flag: bool) -> list[dict]:
    """
    Return alternative hypotheses for urban_flood primary.
    If contradiction_flag is True, escalate water_main_burst probability to 0.38.
    """
    wmb_prob = 0.38 if contradiction_flag else 0.35
    wmb = AlternativeHypothesis(
        type=CrisisType.water_main_burst,
        probability=wmb_prob,
        evidence_for="pipe infrastructure age",
        evidence_against="no excavation reports",
    )
    return [
        wmb.model_dump(mode="json"),
        {
            "type": "storm_drain_overflow",
            "probability": 0.20,
            "evidence_for": "heavy rainfall",
            "evidence_against": "drainage capacity normally handles 42mm/hr",
        },
        {
            "type": "sewer_backup",
            "probability": 0.15,
            "evidence_for": "old sewer lines",
            "evidence_against": "no odor complaints",
        },
    ]


def _alternatives_for_heatwave() -> list[dict]:
    """Return alternative hypotheses for heatwave primary."""
    return [
        {
            "type": "food_poisoning",
            "probability": 0.15,
            "evidence_for": "multiple cases same area",
            "evidence_against": "no common food source",
        },
        {
            "type": "air_quality_event",
            "probability": 0.20,
            "evidence_for": "dust storm forecast",
            "evidence_against": "no AQI spike",
        },
    ]


def _build_alternatives(inferred_type: str, contradiction_flag: bool) -> list[dict]:
    """Route to the correct alternative set based on inferred_type."""
    if inferred_type == CrisisType.urban_flood.value:
        return _alternatives_for_flood(contradiction_flag)
    if inferred_type == CrisisType.heatwave.value:
        return _alternatives_for_heatwave()
    return []


# ─── Verdict Logic ────────────────────────────────────────────────────────────

def _compute_verdict(confidence: float, alternatives: list[dict]) -> str:
    """
    Return 'AMBIGUOUS' if confidence < 0.75 OR any alternative probability > 0.35.
    Otherwise return 'APPROVE'.
    """
    low_confidence     = confidence < 0.75
    strong_alternative = any(a["probability"] > 0.35 for a in alternatives)
    return "AMBIGUOUS" if (low_confidence or strong_alternative) else "APPROVE"


# ─── Reasoning Trace Builder ──────────────────────────────────────────────────

def _build_trace(
    hypothesis: dict,
    alternatives: list[dict],
    verdict: str,
) -> str:
    """Compose a human-readable reasoning trace for the devil's advocate pass."""
    lines: list[str] = [
        "=== NAZAR OS Devil's Advocate Reasoning Trace ===",
        "",
        f"Primary hypothesis: {hypothesis.get('inferred_type')} "
        f"@ {hypothesis.get('location')} "
        f"[confidence={hypothesis.get('confidence')}, "
        f"contradiction_flag={hypothesis.get('contradiction_flag')}]",
        "",
        "-- Alternative Hypotheses Considered --",
    ]

    for alt in alternatives:
        escalation = (
            " [ESCALATED due to contradiction_flag=True]"
            if hypothesis.get("contradiction_flag")
            and alt["type"] == CrisisType.water_main_burst.value
            and alt["probability"] == 0.38
            else ""
        )
        lines.append(
            f"  type={alt['type']}, probability={alt['probability']}{escalation}"
            f"\n    FOR:     {alt['evidence_for']}"
            f"\n    AGAINST: {alt['evidence_against']}"
        )

    lines.append("")
    lines.append("-- Verdict Logic --")

    confidence = hypothesis.get("confidence", 1.0)
    if confidence < 0.75:
        lines.append(f"  confidence={confidence} < 0.75 -> triggers AMBIGUOUS")
    else:
        lines.append(f"  confidence={confidence} >= 0.75 -> confidence threshold passed")

    high_alts = [a for a in alternatives if a["probability"] > 0.35]
    if high_alts:
        for a in high_alts:
            lines.append(
                f"  alternative '{a['type']}' probability={a['probability']} > 0.35 "
                f"-> triggers AMBIGUOUS"
            )
    else:
        lines.append("  no alternative probability > 0.35 -> strong-alternative check passed")

    lines.append("")
    lines.append(f"Final verdict: {verdict}")

    return "\n".join(lines)


# ─── Main Agent Function ───────────────────────────────────────────────────────

def run_devils_advocate(hypothesis: dict) -> dict:
    """
    Challenge a primary CrisisHypothesis with alternative explanations.

    Inputs:  hypothesis (dict) - a CrisisHypothesis dict from signal_fusion output
    Outputs: dict with keys:
               primary (dict), alternatives (list[dict]),
               verdict (str), recommended_action (str), reasoning_trace (str)
    """
    inferred_type      = hypothesis.get("inferred_type", "")
    contradiction_flag = bool(hypothesis.get("contradiction_flag", False))
    confidence         = float(hypothesis.get("confidence", 1.0))

    alternatives      = _build_alternatives(inferred_type, contradiction_flag)
    verdict           = _compute_verdict(confidence, alternatives)
    recommended_action = "VERIFY_FIRST" if verdict == "AMBIGUOUS" else "APPROVE"
    reasoning_trace   = _build_trace(hypothesis, alternatives, verdict)

    top_alt = max(alternatives, key=lambda a: a["probability"]) if alternatives else None
    top_alt_str = f"Alternative {top_alt['type']} probability = {top_alt['probability']:.2f}" if top_alt else "no alternative explanations found"

    agent_summary = (
        f"Primary hypothesis ({inferred_type}) confidence = {confidence:.2f}. "
        f"{top_alt_str}. Verdict: {recommended_action} due to "
        f"{'weak corroboration' if recommended_action == 'VERIFY_FIRST' else 'strong corroboration'}."
    )

    # ─── Groq API Integration with robust fallback ───
    time.sleep(0.3)
    prompt = f"""You are the Devil's Advocate Agent. Primary hypothesis: {inferred_type}, confidence {confidence}. Output JSON: {{"alternative_hypothesis": "string", "probability": 0.0-1.0, "verdict": "VERIFY_FIRST/APPROVE", "summary": "string"}}"""
    
    try:
        from groq_client import GroqClient
        groq_client = GroqClient()
        res = groq_client.structured_call(prompt)
        if res and isinstance(res, dict):
            if "summary" in res:
                agent_summary = str(res["summary"])
            if "verdict" in res:
                raw_verdict = str(res["verdict"])
                if raw_verdict in ["VERIFY_FIRST", "AMBIGUOUS"]:
                    verdict = "AMBIGUOUS"
                    recommended_action = "VERIFY_FIRST"
                else:
                    verdict = "APPROVE"
                    recommended_action = "APPROVE"
            if "alternative_hypothesis" in res and "probability" in res:
                try:
                    alt_hyp = {
                        "type": str(res["alternative_hypothesis"]),
                        "probability": float(res["probability"]),
                        "evidence_for": "Groq LLM counter-analysis",
                        "evidence_against": "Rule-based primary indications"
                    }
                    alternatives.insert(0, alt_hyp)
                except Exception:
                    pass
    except Exception as g_err:
        print(f"Devil's Advocate Groq error, falling back: {g_err}")

    return {
        "primary":            hypothesis,
        "alternatives":       alternatives,
        "verdict":            verdict,
        "recommended_action": recommended_action,
        "reasoning_trace":    reasoning_trace,
        "agent_summary":      agent_summary,
    }
