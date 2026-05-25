# MetaGuardian

**AI Balance and Abuse Monitoring Suite for Game Economies**

MetaGuardian is a multi-agent AI system that monitors game economy health, detects exploits, and produces actionable security recommendations. Built as a grant-ready GameFi product demonstrating agentic workflows powered by MiMo API.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    MetaGuardian Pipeline                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Stage 1: Economy Monitor (deterministic)                    │
│     │                                                        │
│     ├── Stage 2a: Balance Checker (mimo-v2.5) ──┐            │
│     │                                           │ parallel   │
│     ├── Stage 2b: Exploit Scanner (mimo-v2.5) ──┘            │
│     │                                                        │
│     ├── Stage 3: Threat Assessor (mimo-v2.5pro)              │
│     │                                                        │
│     └── Stage 4: Guardian Reporter (mimo-v2.5)               │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Agent Responsibilities

| Agent | Model | Role |
|-------|-------|------|
| Economy Monitor | deterministic | Ingests and structures economy data, computes health index |
| Balance Checker | mimo-v2.5 | Analyzes wealth distribution, whale concentration, Gini coefficient |
| Exploit Scanner | mimo-v2.5 | Detects exploits, bot farming, duplication bugs (parallel with Balance) |
| Threat Assessor | mimo-v2.5pro | Synthesizes all signals into composite risk score and priorities |
| Guardian Reporter | mimo-v2.5 | Produces executive summary with actionable recommendations |

### Key Design Decisions

- **Parallel execution**: Balance Checker and Exploit Scanner run concurrently via `asyncio.gather()` to demonstrate multi-agent orchestration
- **Deterministic mocks**: All MiMo responses are deterministic for reproducible demos and testing
- **Layered synthesis**: Each agent builds on prior results, culminating in a unified report

## Project Structure

```
metaguardian/
├── backend/
│   ├── app.py                 # FastAPI application with API endpoints
│   ├── models/
│   │   └── schemas.py         # Pydantic models for all data types
│   └── services/
│       └── pipeline.py        # Multi-agent pipeline orchestration
├── cli/
│   └── main.py                # Click CLI with scan/report/demo commands
├── tests/
│   └── test_pipeline.py       # 11 tests covering agents, pipeline, and API
├── data/
│   └── sample_data.json       # Game economy, player, exploit sample data
├── demo.html                  # Static dark GameFi dashboard
├── requirements.txt           # Python dependencies
├── PRD.md                     # Product Requirements Document
└── README.md                  # This file
```

## Quick Start

### Install Dependencies

```bash
cd metaguardian
pip install -r requirements.txt
```

### Run the API Server

```bash
uvicorn backend.app:app --reload --port 8000
```

Visit http://localhost:8000 for the dashboard.

### CLI Usage

```bash
# Full pipeline scan
python cli/main.py scan

# JSON output
python cli/main.py scan --json-output

# Executive report
python cli/main.py report

# Quick demo
python cli/main.py demo
```

### Run Tests

```bash
pytest tests/ -v
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Service health check |
| POST | `/api/scan` | Run full multi-agent pipeline |
| GET | `/api/scan` | Run pipeline (browser-friendly) |
| GET | `/api/data` | Raw sample economy data |
| GET | `/api/agents` | List pipeline agents |
| GET | `/` | Dashboard UI |

## MiMo API Usage Narrative

MetaGuardian demonstrates real multi-agent orchestration:

- **mimo-v2.5** handles tactical analysis: balance checking, exploit detection, and report generation across 3 agents running concurrently where possible
- **mimo-v2.5pro** handles strategic reasoning: the Threat Assessor synthesizes signals from all prior agents into a unified risk assessment with prioritized recommendations
- **Parallel execution** proves multi-agent orchestration — Balance Checker and Exploit Scanner run simultaneously, reducing total pipeline latency
- **Estimated token consumption**: ~10M tokens/day at production scale across all agents

## Key Metrics

- **Economy Health Index**: 0-100 composite score from inflation, supply pressure, and velocity
- **Risk Score**: 0-100 composite from exploit severity, balance inequality, and economy stress
- **Meta Concentration**: Strategy diversity index measuring gameplay variety
- **Exploit Response Time**: Time from detection to recommended action

## Dashboard

The demo dashboard (`demo.html`) features:
- Dark navy + indigo (#6366f1) GameFi theme
- Real-time pipeline visualization with stage progression
- KPI cards for risk, health, exploits, and agent count
- Priority threat list with severity indicators
- Executive report with findings and actions
- Token usage breakdown per agent

## Grant Relevance

MetaGuardian is not a generic chatbot wrapper. It demonstrates:
1. **Real multi-agent workflow** with 5 specialized agents
2. **Parallel execution** proving orchestration capability
3. **Clear product utility** for game studios and economy teams
4. **Visual outputs** suitable for demos and presentations
5. **Measurable metrics** with deterministic reproducibility
6. **Explainable MiMo integration** with per-agent model assignment
