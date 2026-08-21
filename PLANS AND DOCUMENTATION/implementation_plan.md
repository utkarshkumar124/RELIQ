# RELIQ (AI Agent Reliability Lab) Bootstrapping Plan

We are building a CI/CD and red-team infrastructure for autonomous AI agents that tests how agents fail, reproduces those failures, and calculates risk-adjusted reliability.

This plan focuses on **Phase A: Skeleton**, which involves setting up the core repository, frontend, backend, and database.

## User Review Required

> [!IMPORTANT]
> - Do you want the repository to be named `reliq` or `ai-reliability-lab`?
> - Are we setting this up in your current directory (`C:\Users\Utkarsh Kumar\Desktop\PROJECTS`)?
> - The plan uses Next.js with TailwindCSS (for quick, aesthetic styling) on the frontend and FastAPI on the backend. Is this acceptable?

## Open Questions

> [!WARNING]
> - Should we use SQLite as the initial local prototype database, or do you want to jump straight into PostgreSQL via Docker? (I recommend SQLite to get the prototype running faster).
> - Do you have a preferred package manager for Next.js (npm, yarn, pnpm)?

## Proposed Changes

### Project Structure & Initialization

We will create the core repository structure as outlined in the master plan.

#### [NEW] `ai-reliability-lab/` (or `reliq/`)
- Initialize a Git repository.
- Create standard directories: `evaluator/`, `scenario-engine/`, `sandbox/`, `replay/`, `failure-engine/`, `regression/`, `tests/`, `examples/`, `docs/`.
- Create `README.md`, `LICENSE`, `docker-compose.yml`, and documentation stubs.

---

### Backend (FastAPI + Python)

We will bootstrap a FastAPI backend to serve as the core API and agent runner.

#### [NEW] `backend/`
- Set up a Python virtual environment.
- Install `fastapi`, `uvicorn`, `sqlalchemy`, and other core dependencies.
- Create basic structure: `main.py`, `models/`, `routes/`, `config.py`.
- Add a basic `/health` endpoint to verify the backend is running.

---

### Frontend (Next.js + TypeScript)

We will initialize a Next.js application designed to look like a premium AI reliability control room.

#### [NEW] `frontend/`
- Initialize Next.js with TypeScript and TailwindCSS (using `npx create-next-app`).
- Set up the initial aesthetic (dark mode, glassmorphism, modern typography like Inter).
- Create a skeleton layout with the main navigation (OVERVIEW, AGENTS, TEST LAB, SCENARIOS, LIVE RUNS, etc.).

## Verification Plan

### Automated Tests
- N/A for this initial skeleton phase.

### Manual Verification
- Start the FastAPI server locally and verify the `/health` endpoint returns 200 OK.
- Start the Next.js development server locally and verify the aesthetic skeleton dashboard renders correctly in the browser without errors.
- Ensure the directories and `README.md` are properly generated.
