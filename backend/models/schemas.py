"""Pydantic schemas for MetaGuardian API."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class SeverityLevel(str, Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"


class AgentStatus(str, Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"


# --- Input Models ---

class ScanRequest(BaseModel):
    scenario: str = Field(default="default", description="Scenario name or 'default' for sample data")
    include_exploits: bool = True
    include_balance: bool = True
    include_meta: bool = True


# --- Agent Output Models ---

class AgentResult(BaseModel):
    agent_name: str
    model: str
    status: AgentStatus = AgentStatus.completed
    tokens_used: int = 0
    duration_ms: float = 0.0
    output: dict = Field(default_factory=dict)


class EconomyHealthResult(BaseModel):
    health_index: float = Field(ge=0, le=100)
    inflation_status: str
    supply_pressure: str
    recommendations: list[str]


class BalanceCheckResult(BaseModel):
    gini_coefficient: float
    whale_concentration: float
    risk_level: SeverityLevel
    flagged_players: list[str]
    recommendations: list[str]


class ExploitScanResult(BaseModel):
    total_signals: int
    critical_count: int
    high_count: int
    exploits: list[dict]
    recommendations: list[str]


class ThreatAssessmentResult(BaseModel):
    overall_risk_score: float = Field(ge=0, le=100)
    priority_threats: list[dict]
    risk_breakdown: dict
    strategic_recommendations: list[str]


class GuardianReport(BaseModel):
    summary: str
    health_index: float
    risk_score: float
    key_findings: list[str]
    immediate_actions: list[str]
    monitoring_recommendations: list[str]
    token_usage_total: int
    agents_run: int
    timestamp: str


# --- API Response Models ---

class PipelineResponse(BaseModel):
    status: str = "success"
    pipeline_id: str
    duration_ms: float
    agents: list[AgentResult]
    report: GuardianReport
    economy_health: Optional[EconomyHealthResult] = None
    balance_check: Optional[BalanceCheckResult] = None
    exploit_scan: Optional[ExploitScanResult] = None
    threat_assessment: Optional[ThreatAssessmentResult] = None


class HealthResponse(BaseModel):
    status: str = "healthy"
    service: str = "MetaGuardian"
    version: str = "1.0.0"
    agents_available: int = 5
