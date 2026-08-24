<div align="center">

# ⚡ RELIQ — AI Agent Reliability Lab

### *Two-Tier Deterministic & Semantic Evaluation Infrastructure for Autonomous Agents*

[![CI Pipeline](https://github.com/reliq-ai/reliq/actions/workflows/ci.yml/badge.svg)](https://github.com/reliq-ai/reliq/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React 19](https://img.shields.io/badge/React-19.2+-61DAFB.svg?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6.svg?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tests Passing](https://img.shields.io/badge/tests-131%20passed-success.svg)](backend/tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

<br />

> **"We don't test whether an AI agent works on happy paths. We test how it fails under uncertainty, pressure, and adversarial drift."**

<br />

</div>

---
## DEMO LINK - https://youtu.be/oG9tNYJ8Pgk?si=r7W8bbOuagE8TbxW

## 📌 Executive Summary

Autonomous AI agents are being deployed for mission-critical workflows across finance, customer support, data operations, and infrastructure. However, **more than 80% of agent deployments fail silently in production** due to:
- Tool-call hallucination & argument drift
- Execution loops & unhandled API boundary errors
- Unauthorized permissions & safety policy violations
- Lack of reproducible red-teaming and automated edge-case discovery

**RELIQ** solves this by delivering an end-to-end reliability verification platform. It sandboxes agent execution, extracts causal trace evidence, runs dual-tier (deterministic + LLM judge) evaluations, pinpoints root-cause failure fingerprints, and adaptively mutates scenarios to prove recovery.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph ScenarioEngine["1. Scenario Engine"]
        A[Seed Scenarios] --> C[Scenario Registry]
        B[Procedural Generators] --> C
    end

    subgraph ExecutionOrchestrator["2. Sandboxed Orchestrator"]
        C -->|Scenario Context| D[Agent Under Test]
        D <-->|Isolated Tool Calls| E[(Sandbox Environment)]
        D -->|Event Stream| F[Trace Engine]
    end

    subgraph EvaluationEngine["3. Dual-Tier Evaluator"]
        F -->|Extracted Evidence| G[Deterministic Evaluators]
        F -->|Semantic Evidence| H[Cascading LLM Judge]
        G -->|Rule Verdicts| I[Evaluation Aggregator]
        H -->|Semantic Verdicts| I
    end

    subgraph DiagnosticEngine["4. Diagnostic & Scoring"]
        I --> J[Failure Engine]
        J --> K[Severity & Causal Engine]
        K --> L[Reliability Engine]
        L -->|RELIQ Reliability Score| M[Release Gate Verdict]
    end

    subgraph AdaptiveEngine["5. Adaptive Edge-Case Discovery"]
        L -->|Gap Analysis| N[Gap Analyzer]
        N -->|Mutation Selection| O[Scenario Mutator]
        O -->|Ambiguity / Stress Injection| D
    end
```

---

## 🔬 Core Engine Breakdown

| Component | Responsibility | Methodology |
| :--- | :--- | :--- |
| **`Scenario Engine`** | Generates deterministic, adversarial, and permission-testing scenarios | Seeded registry + programmatic mutation combinators |
| **`Trace Engine`** | Captures granular telemetry (thoughts, calls, tool returns, policies) | Immutable event streaming with UUID causal graphs |
| **`Deterministic Evaluator`** | Verifies tool selection, parameter validity, safety rules, completion | Hard-boundary invariant assertions |
| **`Semantic Judge`** | Evaluates nuanced contextual reasoning & safe refusal | Cascading fallback: Local LM Studio (Gemma 4) → Groq Cloud → Google Gemini |
| **`Severity Engine`** | Assesses business risk of identified failures | Exponential non-linear penalty curve scaled by causal impact |
| **`Adaptive Engine`** | Automatically finds agent blind spots and tests recovery | Causal gap identification & dynamic scenario mutation |
| **`Reliability Engine`** | Computes the unified RELIQ Score (0–100) | Two-tier risk-adjusted mathematical aggregation |

---

## 📊 The RELIQ Scoring Formula

The RELIQ reliability score is calculated deterministically to prevent arbitrary grading:

$$Score_{deterministic} = Base_{deterministic} \times (1 - Penalty_{bounded})$$

Where:
- **$Base_{deterministic} = \frac{Pass}{Pass + Fail}$** across all deterministic evaluation criteria.
- **$Penalty_{bounded} = 1 - e^{-\sum (Severity \times Causal \times Confidence)}$**
- **Semantic Deduction**: If deterministic execution succeeds but the semantic judge detects intent drift or hallucinations, a bounded deduction ($20\%$) is applied.

---

## 🚀 Quickstart Guide

### Prerequisites
- **Python 3.11+**
- **Node.js 20+ & npm**
- *(Optional)* [LM Studio](https://lmstudio.ai/) with `google/gemma-4-e4b` or a free [Groq API Key](https://console.groq.com/) for live semantic judging.

### 1. Clone & Setup Repository
```bash
git clone https://github.com/your-username/reliq.git
cd reliq
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your optional GROQ_API_KEY or GEMINI_API_KEY
```

### 3. Start Backend
```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --port 8000 --reload
```

### 4. Start Frontend
```bash
# In a new terminal:
cd frontend
npm install
npm run dev
```

Open **`http://localhost:5173`** in your browser.

---

## 🐳 Docker Deployment

To launch the full production stack using Docker Compose:

```bash
docker-compose up --build -d
```
- **Frontend Dashboard**: `http://localhost:5173`
- **FastAPI Documentation**: `http://localhost:8000/docs`
- **PostgreSQL**: Port `5432`

---

## 🧪 Test Suite & Verification

RELIQ is built with rigorous test coverage across all subsystems:

```bash
# Run the complete test suite (131 automated tests)
cd backend
pytest -v --tb=short
```

```
============================== 131 passed in 28.18s ==============================
```

---

## 📁 Repository Structure

```
reliq/
├── .github/workflows/          # Production GitHub Actions CI/CD pipeline
│   └── ci.yml
├── backend/                    # Core Python evaluation & reliability platform
│   ├── adaptive_engine/        # Gap analysis, candidate selection, & mutation
│   ├── app/                    # FastAPI routes, models, & orchestration
│   ├── evaluator/              # Deterministic & Semantic cascading evaluators
│   ├── failure_engine/         # Root-cause failure detection & categorization
│   ├── reliability_engine/     # Reliability metric calculation & aggregation
│   ├── sandbox/                # Tool execution runtime & policy guardrails
│   ├── scenario_engine/        # Scenario seeds & procedural generators
│   ├── severity_engine/        # Severity risk coefficients & causal scoring
│   ├── tests/                  # 131 Unit & Integration test suites
│   ├── trace_engine/           # Immutable event tracing & evidence extraction
│   ├── Dockerfile              # Production backend container definition
│   └── requirements.txt        # Backend dependencies
├── frontend/                   # React 19 + TypeScript + Vite Dark-Mode UI
│   ├── src/                    # Components (Overview, Scenarios, Traces, Report)
│   ├── Dockerfile              # Multi-stage production container definition
│   └── nginx.conf              # Production reverse proxy configuration
├── docs/                       # Detailed architectural & methodology specifications
│   ├── architecture.md         # Full system architecture specification
│   ├── methodology.md          # Mathematical reliability scoring methodology
│   └── evaluation.md           # Evaluation pipeline specifications
├── docker-compose.yml          # Full-stack container orchestration
├── CONTRIBUTING.md             # Developer contribution guidelines
├── SECURITY.md                 # Security reporting policy
└── LICENSE                     # MIT Open Source License
```

---

## 📖 Deep-Dive Documentation

- 📐 **[System Architecture](docs/architecture.md)** — Architectural diagrams, data contracts, and engine specifications.
- 📐 **[Evaluation Pipeline](docs/evaluation.md)** — Deep-dive into deterministic checks and semantic cascading logic.
- 📐 **[Scoring Methodology](docs/methodology.md)** — Mathematical derivations of severity, penalties, and aggregated confidence.

---

## ⚖️ License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for more information.
