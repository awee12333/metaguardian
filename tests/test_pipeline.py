"""Tests for MetaGuardian multi-agent pipeline and API."""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import pytest
from httpx import AsyncClient, ASGITransport

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.app import app
from backend.services.pipeline import (
    run_pipeline,
    load_sample_data,
    economy_monitor_agent,
    balance_checker_agent,
    exploit_scanner_agent,
    threat_assessor_agent,
    guardian_reporter_agent,
)
from backend.models.schemas import (
    PipelineResponse,
    EconomyHealthResult,
    BalanceCheckResult,
    ExploitScanResult,
    SeverityLevel,
)


# --- Data Tests ---

def test_load_sample_data():
    """Test that sample data loads correctly."""
    data = load_sample_data()
    assert "game_economy" in data
    assert "players" in data
    assert "exploit_signals" in data
    assert "market_data" in data
    assert len(data["players"]) == 5
    assert len(data["exploit_signals"]) == 4


# --- Agent Unit Tests ---

@pytest.mark.asyncio
async def test_economy_monitor_agent():
    """Test Economy Monitor produces valid health metrics."""
    data = load_sample_data()
    result = await economy_monitor_agent(data)
    assert result.agent_name == "Economy Monitor"
    assert result.model == "deterministic"
    assert result.status == "completed"
    assert result.tokens_used == 0
    assert "health_index" in result.output
    assert 0 <= result.output["health_index"] <= 100
    assert result.output["inflation_status"] in ("stable", "elevated", "dangerous")


@pytest.mark.asyncio
async def test_balance_checker_agent():
    """Test Balance Checker detects whale concentration."""
    data = load_sample_data()
    result = await balance_checker_agent(data)
    assert result.agent_name == "Balance Checker"
    assert result.model == "mimo-v2.5"
    assert result.tokens_used > 0
    assert result.output["gini_coefficient"] == 0.72
    assert result.output["risk_level"] == "high"
    assert len(result.output["flagged_players"]) > 0


@pytest.mark.asyncio
async def test_exploit_scanner_agent():
    """Test Exploit Scanner identifies threats."""
    data = load_sample_data()
    result = await exploit_scanner_agent(data)
    assert result.agent_name == "Exploit Scanner"
    assert result.model == "mimo-v2.5"
    assert result.output["total_signals"] == 4
    assert result.output["critical_count"] == 1
    assert result.output["high_count"] == 2


@pytest.mark.asyncio
async def test_threat_assessor_agent():
    """Test Threat Assessor synthesizes risk correctly."""
    data = load_sample_data()
    eco = await economy_monitor_agent(data)
    bal = await balance_checker_agent(data)
    exp = await exploit_scanner_agent(data)
    result = await threat_assessor_agent(eco, bal, exp)
    assert result.agent_name == "Threat Assessor"
    assert result.model == "mimo-v2.5pro"
    assert result.tokens_used > 0
    assert 0 <= result.output["overall_risk_score"] <= 100
    assert len(result.output["priority_threats"]) > 0
    assert "exploit_risk" in result.output["risk_breakdown"]


@pytest.mark.asyncio
async def test_full_pipeline():
    """Test complete pipeline execution."""
    result = await run_pipeline(scenario="default")
    assert result.status == "success"
    assert len(result.agents) == 5
    assert result.report.agents_run == 5
    assert result.report.risk_score > 0
    assert result.report.health_index > 0
    assert result.report.token_usage_total > 0
    assert result.duration_ms > 0


@pytest.mark.asyncio
async def test_parallel_execution():
    """Test that Balance Checker and Exploit Scanner run in parallel."""
    data = load_sample_data()
    import time
    start = time.time()
    await asyncio.gather(
        balance_checker_agent(data),
        exploit_scanner_agent(data),
    )
    parallel_time = time.time() - start

    start = time.time()
    await balance_checker_agent(data)
    await exploit_scanner_agent(data)
    sequential_time = time.time() - start

    # Parallel should be faster (or at least not significantly slower)
    assert parallel_time <= sequential_time + 0.05


# --- API Tests ---

@pytest.mark.asyncio
async def test_health_endpoint():
    """Test /health endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "MetaGuardian"
    assert data["agents_available"] == 5


@pytest.mark.asyncio
async def test_scan_endpoint():
    """Test /api/scan POST endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/scan", json={"scenario": "default"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert len(data["agents"]) == 5
    assert data["report"]["risk_score"] > 0


@pytest.mark.asyncio
async def test_agents_endpoint():
    """Test /api/agents endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/agents")
    assert response.status_code == 200
    data = response.json()
    assert len(data["agents"]) == 5
    models = [a["model"] for a in data["agents"]]
    assert "deterministic" in models
    assert "mimo-v2.5" in models
    assert "mimo-v2.5pro" in models


@pytest.mark.asyncio
async def test_data_endpoint():
    """Test /api/data endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/data")
    assert response.status_code == 200
    data = response.json()
    assert "game_economy" in data
    assert "players" in data
