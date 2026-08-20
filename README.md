# RELIQ (AI Agent Reliability Lab)

> **"We don't test whether an AI agent works. We test how it fails."**

## Problem
Autonomous AI agents are increasingly deployed for consequential work, yet industry benchmarks report failure on the majority of real-world tasks attempted. Teams typically ship agents against a handful of manually written test prompts, so real failure modes such as tool-call loops, hallucinated confidence, unsafe destructive actions, and silent goal drift often surface only after deployment on live data.

## Solution
RELIQ is a CI/CD and red-team infrastructure for autonomous AI agents. We automatically generate adversarial tests, safely execute them in a sandbox, reproduce failures, diagnose why they happened, and track reliability across agent versions.

## Documentation

For a deep dive into how RELIQ works, see the documentation:
- [Architecture](docs/architecture.md): Complete technical architecture and data flow
- [Evaluation](docs/evaluation.md): How agents are tested and evaluated
- [Methodology](docs/methodology.md): How reliability scores, severity, and metrics are calculated

## Quick Start
Start the core infrastructure (PostgreSQL database):
```bash
docker-compose up -d
```

## License
MIT
