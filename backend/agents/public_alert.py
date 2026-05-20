import hashlib
from typing import Dict, Any

def run_public_alert(hypothesis: dict, city_state: dict) -> dict:
    """
    Public Alert Agent: Formulates early public broadcast and alerting strategy.
    
    Inputs:  hypothesis (dict) - primary CrisisHypothesis dict
             city_state (dict) - current city state dict
    Outputs: dict with keys:
               agent_summary (str)
               vote (str)
               reasoning (str)
    """
    confidence = float(hypothesis.get("confidence", 0.70))
    location = hypothesis.get("location", "G-10")
    crisis_type = hypothesis.get("inferred_type", "urban_flood")
    if hasattr(crisis_type, "value"):
        crisis_type = crisis_type.value
    crisis_type = str(crisis_type)

    vote = "deploy" if confidence >= 0.50 else "verify"

    if confidence >= 0.70:
        decision = "emergency public alert (DEPLOY)"
        action = "Deploying SMS/radio templates immediately"
    elif confidence >= 0.50:
        decision = "staged warning (DEPLOY_STAGED)"
        action = "Prepare SMS/radio templates and monitor closely"
    else:
        decision = "staged advisory (VERIFY_FIRST)"
        action = "Prepare SMS/radio templates for potential escalation"

    agent_summary = (
        f"Confidence {'above' if confidence >= 0.7 else 'below'} 0.7 ({confidence:.2f}) – "
        f"issuing {decision} to {location}. {action}."
    )
    
    # ─── Groq API Integration with robust fallback ───
    import time
    time.sleep(0.3)
    prompt = f"""You are generating an emergency SMS alert for {location} regarding a {crisis_type} crisis. Confidence: {confidence}.
Output JSON format EXACTLY:
{{
  "level": "NONE/ADVISORY/WARNING/EMERGENCY",
  "sms_english": "Short emergency text in English (max 160 chars)",
  "sms_urdu": "Short emergency text in proper Nastaliq Urdu script (max 160 chars)",
  "summary": "Brief 1-sentence reasoning for the alert decision"
}}"""
    
    sms_english = f"Alert: {crisis_type} detected in {location}. Please stay safe."
    sms_urdu = f"انتباہ: {location} میں {crisis_type} کی اطلاع ہے۔ براہ کرم محفوظ رہیں۔"

    try:
        from groq_client import GroqClient
        groq_client = GroqClient()
        res = groq_client.structured_call(prompt)
        if res and isinstance(res, dict):
            if "summary" in res:
                agent_summary = str(res["summary"])
            if "sms_english" in res:
                sms_english = str(res["sms_english"])
            if "sms_urdu" in res:
                sms_urdu = str(res["sms_urdu"])
            if "level" in res:
                raw_level = str(res["level"]).upper()
                if raw_level in ["WARNING", "EMERGENCY"]:
                    vote = "deploy"
                else:
                    vote = "verify"
    except Exception as g_err:
        print(f"Public Alert Groq error, falling back: {g_err}")

    return {
        "vote": vote,
        "reasoning": f"Public hazard alert recommended for {location} due to active {crisis_type}.",
        "agent_summary": agent_summary,
        "sms_english": sms_english,
        "sms_urdu": sms_urdu,
        "reasoning_trace": f"Public Alert Agent evaluated {crisis_type} at {location}."
    }
