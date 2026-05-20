"""
NAZAR OS — Pydantic Data Models
All timestamps use PKT timezone (UTC+5).
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


# ─── Enums ────────────────────────────────────────────────────────────────────

class SignalSource(str, Enum):
    social = "social"
    weather = "weather"
    traffic = "traffic"
    field_report = "field_report"


class CrisisType(str, Enum):
    urban_flood = "urban_flood"
    water_main_burst = "water_main_burst"
    heatwave = "heatwave"
    infrastructure_failure = "infrastructure_failure"
    fire = "fire"
    earthquake = "earthquake"
    landslide = "landslide"
    accident = "accident"


# ─── Models ───────────────────────────────────────────────────────────────────

class Signal(BaseModel):
    """Raw incoming signal from any data source."""
    id: str
    timestamp: str                          # PKT (UTC+5)
    text: str
    source: SignalSource
    raw_location: str
    credibility: float = Field(ge=0.0, le=1.0)
    language: str
    contradicts: Optional[str] = None      # id of conflicting signal, if any


class CrisisHypothesis(BaseModel):
    """Agent-inferred hypothesis about an ongoing or emerging crisis."""
    crisis_id: str
    inferred_type: CrisisType
    location: str
    confidence: float = Field(ge=0.0, le=1.0)
    source_count: int
    contradiction_flag: bool
    mention_velocity: float                 # mentions per minute
    signals_summary: str                    # Dynamic summary of supporting evidence (e.g. weather, social count)
    timestamp: str                          # PKT (UTC+5)


class AlternativeHypothesis(BaseModel):
    """A competing explanation considered alongside the primary hypothesis."""
    type: CrisisType
    probability: float = Field(ge=0.0, le=1.0)
    evidence_for: str
    evidence_against: str


class AllocationPlan(BaseModel):
    """Resource allocation output produced by the allocation agent."""
    crisis_id: str
    allocations: dict                       # resource_name -> quantity/unit
    trade_off_statement: str
    unmet_needs: list[str]
    ethics_conditions: list[str]


class CascadeRisk(BaseModel):
    """A secondary risk that may be triggered by the primary crisis."""
    risk_name: str
    trigger: str
    effect: str
    time_to_impact_min: int
    probability: float = Field(ge=0.0, le=1.0)
    preemptive_action: str


class EthicsVerdict(BaseModel):
    """Fairness and equity assessment produced by the ethics agent."""
    geographic_equity_status: str
    vulnerable_population_status: str
    hospital_equity_recommendation: str
    bias_check_result: str
    overall_verdict: str
    conditions: list[str]


class AgentTrace(BaseModel):
    """Full reasoning and execution trace for a single agent run."""
    trace_id: str
    agent_name: str
    timestamp: str                          # PKT (UTC+5)
    inputs_summary: str
    processing_steps: list[str]
    output_summary: str
    latency_ms: int
    cost_estimate: str
    reasoning_trace: str                    # required by NAZAR OS code rules


class IncidentReport(BaseModel):
    """Longitudinal record of a crisis incident across its lifecycle."""
    incident_id: str
    phase: str                              # e.g. detection / escalation / resolution
    confidence_history: list[dict]          # [{timestamp, confidence}, ...]
    active_hypotheses: list                 # list of CrisisHypothesis or AlternativeHypothesis
    resolution: str
    correction_issued: bool
