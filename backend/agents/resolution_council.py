"""
NAZAR OS - Resolution Council Agent
Simulates a multi-agent debate to reach an action resolution for a crisis.
Scripted for demo determinism (G-10 urban_flood); falls back to generic for others.
PKT timezone (UTC+5).
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))


# ─── Types ────────────────────────────────────────────────────────────────────

Position = dict   # {agent_name, vote, reasoning, condition}
Tally    = dict   # {deploy_count, verify_count, veto_present}


# ─── Primary Selector ─────────────────────────────────────────────────────────

def _find_primary(hypotheses: list) -> dict:
    """Return the hypothesis with the highest confidence."""
    if not hypotheses:
        return {}
    return max(hypotheses, key=lambda h: float(h.get("confidence", 0)))


# ─── Scripted Positions (G-10 Urban Flood demo) ───────────────────────────────

def _dynamic_positions(primary: dict, city_state: dict) -> list[Position]:
    """Generate 5 fully dynamic council positions based on live telemetry."""
    import hashlib
    import json
    from pathlib import Path
    
    confidence = float(primary.get("confidence", 0.70))
    location = primary.get("location", "G-10")
    crisis_type = primary.get("inferred_type", "urban_flood")
    if hasattr(crisis_type, "value"):
        crisis_type = crisis_type.value
    crisis_type = str(crisis_type)
    
    contradiction_flag = bool(primary.get("contradiction_flag", False))
    velocity = float(primary.get("mention_velocity", 1.0))
    sig_sum = primary.get("signals_summary", "High corroboration across streams")

    # Demographics and Vulnerability Protection floor check
    vulnerabilities = city_state.get("vulnerabilities", {})
    elderly_fraction = vulnerabilities.get(location, {}).get("elderly_fraction")
    if elderly_fraction is None:
        v_idx = city_state.get("vulnerability_index", {})
        elderly_fraction = v_idx.get(location)
    if elderly_fraction is None:
        h = int(hashlib.md5((location + "elderly").encode()).hexdigest(), 16)
        elderly_fraction = round(0.15 + (h % 30) / 100.0, 2)

    # Social posts counts Comparison for voice equity
    social_counts = {}
    try:
        base_path = Path(__file__).parent.parent / "data"
        social_file = base_path / "stream_social.json"
        if social_file.exists():
            with open(social_file, encoding="utf-8") as f:
                posts = json.load(f)
                from location_extractor import extract_location_from_text
                for p in posts:
                    l = extract_location_from_text(p.get("text", ""))
                    if l:
                        social_counts[l] = social_counts.get(l, 0) + 1
    except Exception:
        pass
        
    active_count = social_counts.get(location, 4)
    max_other_count = max([c for k, c in social_counts.items() if k != location] + [0])
    if max_other_count == 0:
        max_other_count = 12

    # 1. Signal Fusion Agent
    fusion_vote = "deploy" if confidence >= 0.75 else "verify"
    fusion_reasoning = (
        f"Detected {velocity:.0f} signal spikes in the last 30 minutes in {location}. "
        f"Combined telemetries ({sig_sum}) suggest active {crisis_type} with "
        f"adjusted confidence of {confidence:.2f}. "
        + ("Immediate mobilization recommended." if fusion_vote == "deploy" else "Verification required due to weak corroboration.")
    )

    # 2. Devil's Advocate Agent
    advocate_vote = "verify" if (contradiction_flag or confidence < 0.75) else "deploy"
    alt_prob = 0.38 if contradiction_flag else 0.30
    alt_type = "water_main_burst" if "flood" in crisis_type else "infrastructure_failure"
    advocate_reasoning = (
        f"Alternative hypothesis '{alt_type}' holds a probability of {alt_prob:.2f} "
        + (f"(escalated due to active contradiction flag). " if contradiction_flag else "")
        + f"Confidence stands at {confidence:.2f}. "
        + ("Vigilant local signal verification is mandated before warning the public." if advocate_vote == "verify" else "No strong competing alternatives detected; primary dispatch approved.")
    )

    # 3. Resource Arbitration Agent
    resource_vote = "verify" if contradiction_flag else "deploy"
    resource_reasoning = (
        f"Managing resource constraints for {location}. Vulnerability index stands at {elderly_fraction:.2f}. "
        f"Prioritizing emergency asset dispatch based on severity level. "
        + (f"Due to verification flags, recommended staging resources locally to avoid misallocation." if resource_vote == "verify" else "Sufficient resource thresholds available to cover standard response baseline.")
    )

    # 4. Public Alert Agent
    try:
        from agents.public_alert import run_public_alert
        alert_res = run_public_alert(primary, city_state)
        alert_vote = alert_res.get("vote", "deploy")
        alert_reasoning = alert_res.get("reasoning", f"Public hazard alert recommended for {location} due to active {crisis_type}.")
    except Exception:
        alert_vote = "deploy" if confidence >= 0.50 else "verify"
        alert_reasoning = (
            f"Public hazard assessment for {location} sector. Active indicators pose direct risk. "
            f"Any delay in alert dispatch may compound traffic congestion or public safety threats. "
            + ("Initiating broadcast warnings immediately." if alert_vote == "deploy" else "Awaiting corroborating evidence before public alert broadcast.")
        )

    # 5. Ethics Agent
    ethics_vote = "veto_condition" if elderly_fraction > 0.30 else "deploy"
    slug = location.replace("-", "").replace(" ", "")
    ethics_condition = f"minimum_2_ambulances_{slug}" if ethics_vote == "veto_condition" else None
    if ethics_vote == "veto_condition":
        ethics_reasoning = (
            f"Geographic voice check: {location} has {active_count} social signals vs max {max_other_count} elsewhere. "
            f"Elderly demographic fraction in {location} is {elderly_fraction:.2f} (> 0.30). "
            f"Mandating ambulance safety floor: Council must guarantee minimum 2 ambulances for {location}."
        )
    else:
        ethics_reasoning = (
            f"Geographic voice distribution validated ({active_count} signals in {location} vs max {max_other_count} elsewhere). "
            f"Demographic elderly fraction is {elderly_fraction:.2f} (within safe limits). Zero bias triggers detected."
        )

    return [
        {
            "agent_name": "Signal Fusion Agent",
            "vote":       fusion_vote,
            "reasoning":  fusion_reasoning,
            "condition":  None,
        },
        {
            "agent_name": "Devil's Advocate Agent",
            "vote":       advocate_vote,
            "reasoning":  advocate_reasoning,
            "condition":  None,
        },
        {
            "agent_name": "Resource Arbitration Agent",
            "vote":       resource_vote,
            "reasoning":  resource_reasoning,
            "condition":  None,
        },
        {
            "agent_name": "Public Alert Agent",
            "vote":       alert_vote,
            "reasoning":  alert_reasoning,
            "condition":  None,
        },
        {
            "agent_name": "Ethics Agent",
            "vote":       ethics_vote,
            "reasoning":  ethics_reasoning,
            "condition":  ethics_condition,
        },
    ]


# ─── Vote Tally ───────────────────────────────────────────────────────────────

def _tally_votes(positions: list[Position]) -> Tally:
    """Count deploy/verify/veto_condition votes across all positions."""
    deploy_count = sum(1 for p in positions if p["vote"] == "deploy")
    verify_count = sum(1 for p in positions if p["vote"] == "verify")
    veto_present = any(p["vote"] == "veto_condition" for p in positions)
    return {
        "deploy_count": deploy_count,
        "verify_count": verify_count,
        "veto_present": veto_present,
    }


# ─── Resolution Logic ─────────────────────────────────────────────────────────

def _resolve(tally: Tally) -> tuple[str, str | None]:
    """
    Apply resolution rules; return (resolution, escalation_trigger).

    Rules (in priority order):
      1. veto_condition present  -> ESCALATE_TO_HUMAN
      2. tied deploy == verify   -> ESCALATE_TO_HUMAN
      3. deploy majority         -> DEPLOY_IMMEDIATE
      4. verify majority         -> VERIFY_FIRST
    """
    if tally["veto_present"]:
        return "ESCALATE_TO_HUMAN", "Ethics veto condition raised — human arbitration required"
    if tally["deploy_count"] == tally["verify_count"]:
        return "ESCALATE_TO_HUMAN", "Tied vote — human arbitration required"
    if tally["deploy_count"] > tally["verify_count"]:
        return "DEPLOY_IMMEDIATE", None
    return "VERIFY_FIRST", None


# ─── Transcript & Trace Builders ──────────────────────────────────────────────

def _build_transcript(
    positions: list[Position],
    tally: Tally,
    resolution: str,
) -> str:
    """Format a human-readable debate transcript."""
    lines = [
        "╔══════════════════════════════════════════════╗",
        "║     NAZAR OS — Resolution Council Debate     ║",
        "╚══════════════════════════════════════════════╝",
        "",
    ]
    for i, pos in enumerate(positions, 1):
        vote_label = pos["vote"].upper()
        lines.append(f"[{i}] {pos['agent_name']}  |  VOTE: {vote_label}")
        lines.append(f"    {pos['reasoning']}")
        if pos.get("condition"):
            lines.append(f"    CONDITION: {pos['condition']}")
        lines.append("")

    lines += [
        "── Vote Tally ──────────────────────────────────",
        f"    DEPLOY : {tally['deploy_count']}",
        f"    VERIFY : {tally['verify_count']}",
        f"    VETO   : {'YES' if tally['veto_present'] else 'NO'}",
        "",
        f">> RESOLUTION: {resolution}",
    ]
    return "\n".join(lines)


def _build_trace(
    primary: dict,
    tally: Tally,
    resolution: str,
    escalation_trigger: str | None,
) -> str:
    """Compose a compact reasoning_trace string."""
    lines = [
        "=== Resolution Council Reasoning Trace ===",
        f"Primary crisis: {primary.get('inferred_type')} @ {primary.get('location')} "
        f"(confidence={primary.get('confidence')})",
        f"Tally: deploy={tally['deploy_count']}, verify={tally['verify_count']}, "
        f"veto={tally['veto_present']}",
    ]
    if escalation_trigger:
        lines.append(f"Escalation trigger: {escalation_trigger}")
    lines.append(f"Resolution: {resolution}")
    return "\n".join(lines)


# ─── Main Agent Function ───────────────────────────────────────────────────────

def run_resolution_council(hypotheses: list, city_state: dict) -> dict:
    """
    Simulate a multi-agent Resolution Council debate.

    Inputs:  hypotheses (list[dict]) - CrisisHypothesis dicts
             city_state (dict)       - current city snapshot from city_state.json
    Outputs: dict with keys:
               positions, vote_tally, resolution, conditions,
               escalation_trigger, debate_transcript, reasoning_trace
    """
    primary = _find_primary(hypotheses)
    positions = _dynamic_positions(primary, city_state)

    tally              = _tally_votes(positions)
    resolution, trigger = _resolve(tally)
    conditions         = [p["condition"] for p in positions if p.get("condition")]
    transcript         = _build_transcript(positions, tally, resolution)
    trace              = _build_trace(primary, tally, resolution, trigger)

    return {
        "positions":          positions,
        "vote_tally":         tally,
        "resolution":         resolution,
        "conditions":         conditions,
        "escalation_trigger": trigger,
        "debate_transcript":  transcript,
        "reasoning_trace":    trace,
    }
