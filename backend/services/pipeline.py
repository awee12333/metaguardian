"""Multi-agent pipeline orchestration for MetaGuardian.

Implements 5-agent pipeline:
1. Economy Monitor (deterministic) - ingests and structures economy data
2. Balance Checker (mimo-v2.5) - analyzes wealth distribution
3. Exploit Scanner (mimo-v2.5) - parallel with Balance Checker
4. Threat Assessor (mimo-v2.5pro) - synthesizes risk from all signals
5. Guardian Reporter (mimo-v2.5) - produces final executive report
"""
from __future__ import annotations

import asyncio
import json
import time
import uuid
from pathlib import Path
from datetime import datetime, timezone

from backend.models.schemas import (
    AgentResult,
    AgentStatus,
    BalanceCheckResult,
    EconomyHealthResult,
    ExploitScanResult,
    GuardianReport,
    PipelineResponse,
    SeverityLevel,
    ThreatAssessmentResult,
)

DATA_PATH = Path(__file__).parent.parent.parent / "data" / "sample_data.json"


def load_sample_data() -> dict:
    """Load sample game economy data."""
    with open(DATA_PATH) as f:
        return json.load(f)


# --- Agent Implementations (deterministic mock MiMo responses) ---

async def economy_monitor_agent(data: dict) -> AgentResult:
    """Agent 1: Economy Health Monitor (deterministic collector)."""
    start = time.time()
    await asyncio.sleep(0.05)  # Simulate processing

    economy = data["game_economy"]
    net_flow = economy["net_flow"]
    inflation = economy["inflation_rate"]

    if inflation > 0.05:
        inflation_status = "dangerous"
        supply_pressure = "high"
    elif inflation > 0.02:
        inflation_status = "elevated"
        supply_pressure = "moderate"
    else:
        inflation_status = "stable"
        supply_pressure = "low"

    health_index = max(0, min(100, 100 - (inflation * 500) - (net_flow / 1000000)))

    recommendations = []
    if inflation > 0.02:
        recommendations.append("Increase gold sinks to reduce inflation pressure")
    if economy["gini_coefficient"] > 0.6:
        recommendations.append("Implement progressive taxation on high-value trades")
    if net_flow > 2000000:
        recommendations.append("Reduce daily mint rate or increase burn mechanisms")

    result = EconomyHealthResult(
        health_index=round(health_index, 1),
        inflation_status=inflation_status,
        supply_pressure=supply_pressure,
        recommendations=recommendations,
    )

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Economy Monitor",
        model="deterministic",
        status=AgentStatus.completed,
        tokens_used=0,
        duration_ms=round(duration, 2),
        output=result.model_dump(),
    )


async def balance_checker_agent(data: dict) -> AgentResult:
    """Agent 2: Balance Checker (mimo-v2.5 mock)."""
    start = time.time()
    await asyncio.sleep(0.08)  # Simulate MiMo inference

    players = data["players"]
    economy = data["game_economy"]

    total_balance = sum(p["balance"] for p in players)
    whale_balance = sum(p["balance"] for p in players if p["flag"] == "whale")
    whale_concentration = whale_balance / total_balance if total_balance > 0 else 0

    flagged = [p["id"] for p in players if p["flag"] in ("suspicious", "bot_suspect", "whale")]

    gini = economy["gini_coefficient"]
    if gini > 0.7:
        risk_level = SeverityLevel.high
    elif gini > 0.5:
        risk_level = SeverityLevel.medium
    else:
        risk_level = SeverityLevel.low

    recommendations = [
        "Monitor whale wallets P001 and P002 for coordinated activity",
        "Consider balance caps or diminishing returns for top holders",
        "Investigate P003 rapid accumulation pattern",
    ]

    result = BalanceCheckResult(
        gini_coefficient=gini,
        whale_concentration=round(whale_concentration, 3),
        risk_level=risk_level,
        flagged_players=flagged,
        recommendations=recommendations,
    )

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Balance Checker",
        model="mimo-v2.5",
        status=AgentStatus.completed,
        tokens_used=1250,
        duration_ms=round(duration, 2),
        output=result.model_dump(),
    )


async def exploit_scanner_agent(data: dict) -> AgentResult:
    """Agent 3: Exploit Scanner (mimo-v2.5 mock) - runs parallel with Balance Checker."""
    start = time.time()
    await asyncio.sleep(0.07)  # Simulate MiMo inference

    exploits = data["exploit_signals"]
    critical_count = sum(1 for e in exploits if e["severity"] == "critical")
    high_count = sum(1 for e in exploits if e["severity"] == "high")

    recommendations = []
    if critical_count > 0:
        recommendations.append("URGENT: Patch item duplication exploit immediately")
    if high_count > 0:
        recommendations.append("Deploy bot detection countermeasures within 24h")
        recommendations.append("Rate-limit API calls from flagged clients")
    recommendations.append("Audit trade cancellation flow for race conditions")

    result = ExploitScanResult(
        total_signals=len(exploits),
        critical_count=critical_count,
        high_count=high_count,
        exploits=exploits,
        recommendations=recommendations,
    )

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Exploit Scanner",
        model="mimo-v2.5",
        status=AgentStatus.completed,
        tokens_used=1480,
        duration_ms=round(duration, 2),
        output=result.model_dump(),
    )


async def threat_assessor_agent(
    economy_result: AgentResult,
    balance_result: AgentResult,
    exploit_result: AgentResult,
) -> AgentResult:
    """Agent 4: Threat Assessor (mimo-v2.5pro mock) - synthesizes all signals."""
    start = time.time()
    await asyncio.sleep(0.12)  # Simulate deeper MiMo-pro inference

    eco = economy_result.output
    bal = balance_result.output
    exp = exploit_result.output

    # Composite risk score
    exploit_risk = min(40, exp["critical_count"] * 20 + exp["high_count"] * 10)
    balance_risk = min(30, bal["gini_coefficient"] * 30)
    economy_risk = min(30, (100 - eco["health_index"]) * 0.3)
    overall_risk = round(exploit_risk + balance_risk + economy_risk, 1)

    priority_threats = [
        {"threat": "Item Duplication Exploit", "severity": "critical", "impact_score": 95, "urgency": "immediate"},
        {"threat": "Bot Farming Network", "severity": "high", "impact_score": 72, "urgency": "24h"},
        {"threat": "Whale Market Manipulation", "severity": "medium", "impact_score": 58, "urgency": "48h"},
    ]

    risk_breakdown = {
        "exploit_risk": exploit_risk,
        "balance_risk": round(balance_risk, 1),
        "economy_risk": round(economy_risk, 1),
    }

    strategic_recommendations = [
        "Deploy emergency hotfix for trade cancellation exploit (EX001)",
        "Implement real-time bot detection using session pattern analysis",
        "Introduce progressive gold sinks targeting top 1% holders",
        "Establish automated circuit breakers for abnormal trade volumes",
        "Schedule economy rebalance patch within 7 days",
    ]

    result = ThreatAssessmentResult(
        overall_risk_score=overall_risk,
        priority_threats=priority_threats,
        risk_breakdown=risk_breakdown,
        strategic_recommendations=strategic_recommendations,
    )

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Threat Assessor",
        model="mimo-v2.5pro",
        status=AgentStatus.completed,
        tokens_used=2850,
        duration_ms=round(duration, 2),
        output=result.model_dump(),
    )


async def guardian_reporter_agent(
    threat_result: AgentResult,
    economy_result: AgentResult,
    all_agents: list[AgentResult],
) -> AgentResult:
    """Agent 5: Guardian Reporter (mimo-v2.5 mock) - produces executive summary."""
    start = time.time()
    await asyncio.sleep(0.06)  # Simulate MiMo inference

    threat = threat_result.output
    eco = economy_result.output
    total_tokens = sum(a.tokens_used for a in all_agents) + 980  # Include self

    report = GuardianReport(
        summary=(
            f"MetaGuardian detected {threat['overall_risk_score']:.0f}/100 overall risk. "
            f"Critical exploit (item duplication) requires immediate patching. "
            f"Economy health at {eco['health_index']}/100 with elevated inflation. "
            f"Bot farming and whale manipulation require monitoring."
        ),
        health_index=eco["health_index"],
        risk_score=threat["overall_risk_score"],
        key_findings=[
            "Critical item duplication exploit active (EX001)",
            "Bot farming network detected with 2100 trades/24h",
            "Whale concentration at 97.5% of sampled balances",
            "Economy inflation elevated at 3.4%",
            "Meta diversity critically low (0.31 index)",
        ],
        immediate_actions=[
            "Hotfix trade cancellation race condition",
            "Suspend flagged bot accounts pending review",
            "Enable enhanced monitoring on whale wallets",
        ],
        monitoring_recommendations=[
            "Track inflation rate daily with 2% alert threshold",
            "Monitor strategy diversity index weekly",
            "Audit top 10 traders for wash trading patterns",
        ],
        token_usage_total=total_tokens,
        agents_run=len(all_agents) + 1,  # Include self (reporter)
        timestamp=datetime.now(timezone.utc).isoformat(),
    )

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Guardian Reporter",
        model="mimo-v2.5",
        status=AgentStatus.completed,
        tokens_used=980,
        duration_ms=round(duration, 2),
        output=report.model_dump(),
    )


# --- Pipeline Orchestrator ---

async def run_pipeline(scenario: str = "default") -> PipelineResponse:
    """Execute the full 5-agent MetaGuardian pipeline.

    Pipeline flow:
    1. Economy Monitor (deterministic)
    2. Balance Checker + Exploit Scanner (parallel via asyncio.gather)
    3. Threat Assessor (synthesizes 1+2+3)
    4. Guardian Reporter (final report)
    """
    pipeline_start = time.time()
    pipeline_id = str(uuid.uuid4())[:8]

    # Load data
    data = load_sample_data()

    # Stage 1: Economy Monitor (deterministic)
    economy_result = await economy_monitor_agent(data)

    # Stage 2: Balance Checker + Exploit Scanner (parallel)
    balance_result, exploit_result = await asyncio.gather(
        balance_checker_agent(data),
        exploit_scanner_agent(data),
    )

    # Stage 3: Threat Assessor (synthesizes all prior results)
    threat_result = await threat_assessor_agent(economy_result, balance_result, exploit_result)

    # Stage 4: Guardian Reporter (final executive summary)
    all_agents = [economy_result, balance_result, exploit_result, threat_result]
    reporter_result = await guardian_reporter_agent(threat_result, economy_result, all_agents)

    all_agents.append(reporter_result)

    # Build response
    total_duration = (time.time() - pipeline_start) * 1000
    report = GuardianReport(**reporter_result.output)

    return PipelineResponse(
        status="success",
        pipeline_id=pipeline_id,
        duration_ms=round(total_duration, 2),
        agents=all_agents,
        report=report,
        economy_health=EconomyHealthResult(**economy_result.output),
        balance_check=BalanceCheckResult(**balance_result.output),
        exploit_scan=ExploitScanResult(**exploit_result.output),
        threat_assessment=ThreatAssessmentResult(**threat_result.output),
    )
