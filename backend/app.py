"""MetaGuardian FastAPI Application.

AI balance and abuse monitoring suite for game economies.
Multi-agent pipeline: Economy Monitor → Balance Checker ∥ Exploit Scanner → Threat Assessor → Guardian Reporter
"""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse

from backend.models.schemas import (
    HealthResponse,
    PipelineResponse,
    ScanRequest,
)
from backend.services.pipeline import run_pipeline, load_sample_data

app = FastAPI(
    title="MetaGuardian",
    description="AI balance and abuse monitoring suite for game economies",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DEMO_HTML = Path(__file__).parent.parent / "demo.html"


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Service health check endpoint."""
    return HealthResponse()


@app.post("/api/scan", response_model=PipelineResponse)
async def run_scan(request: ScanRequest = None):
    """Run the full MetaGuardian multi-agent pipeline."""
    if request is None:
        request = ScanRequest()
    try:
        result = await run_pipeline(scenario=request.scenario)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/scan", response_model=PipelineResponse)
async def run_scan_get():
    """Run pipeline via GET for easy browser testing."""
    result = await run_pipeline(scenario="default")
    return result


@app.get("/api/data")
async def get_sample_data():
    """Return raw sample game economy data."""
    return load_sample_data()


@app.get("/api/agents")
async def list_agents():
    """List available agents in the pipeline."""
    return {
        "agents": [
            {"name": "Economy Monitor", "model": "deterministic", "stage": 1, "description": "Ingests and structures economy data"},
            {"name": "Balance Checker", "model": "mimo-v2.5", "stage": 2, "description": "Analyzes wealth distribution and whale activity"},
            {"name": "Exploit Scanner", "model": "mimo-v2.5", "stage": 2, "description": "Detects exploits and abuse patterns"},
            {"name": "Threat Assessor", "model": "mimo-v2.5pro", "stage": 3, "description": "Synthesizes risk from all signals"},
            {"name": "Guardian Reporter", "model": "mimo-v2.5", "stage": 4, "description": "Produces executive summary and recommendations"},
        ]
    }


@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    """Serve the demo dashboard."""
    if DEMO_HTML.exists():
        return HTMLResponse(content=DEMO_HTML.read_text())
    return HTMLResponse(content="<h1>MetaGuardian</h1><p>Demo dashboard not found. Run from project root.</p>")
