# RELIQ --- System Architecture

**Project:** RELIQ --- AI Agent Reliability Lab\
**Version:** 1.0\
**Architecture Status:** Normative\
**Primary Goal:** Build a reproducible reliability laboratory for
autonomous AI agents.

------------------------------------------------------------------------

## 1. Architecture Overview

RELIQ is a modular AI-agent evaluation and reliability platform designed
to:

1.  connect to a controlled AI agent,
2.  understand the agent's capabilities,
3.  generate structured evaluation scenarios,
4.  execute the agent inside an isolated environment,
5.  intercept and record its behavior,
6.  evaluate the execution using deterministic and model-based
    evaluators,
7.  classify failures,
8.  assign severity,
9.  calculate a risk-adjusted reliability score,
10. create replayable failure capsules,
11. compare agent versions,
12. detect regressions,
13. adapt future testing based on discovered weaknesses.

The architecture follows one core principle:

> Evidence must flow upward through the system before a reliability
> score is produced.

Canonical flow:

``` text
Agent
→ Scenario
→ Sandbox
→ Execution
→ Trace
→ Evidence
→ Evaluation
→ Failure
→ Severity
→ Reliability
→ Replay
→ Regression
```

------------------------------------------------------------------------

## 2. Architectural Philosophy

RELIQ is **not** designed as a conventional chatbot dashboard.

It is an evaluation infrastructure.

The dashboard is the presentation layer. The backend and evaluation
engines are authoritative.

The architecture prioritizes:

-   reproducibility,
-   observability,
-   isolation,
-   deterministic evaluation,
-   modularity,
-   explainability,
-   versioning,
-   evidence preservation,
-   replayability,
-   extensibility.

------------------------------------------------------------------------

## 3. High-Level System Architecture

``` text
                         ┌─────────────────────────────┐
                         │        RELIQ CONTROL ROOM   │
                         │                             │
                         │          Next.js            │
                         │        TypeScript           │
                         │                             │
                         │ Overview / Agents / Lab     │
                         │ Scenarios / Runs / Failures │
                         │ Replay / Regression         │
                         └──────────────┬──────────────┘
                                        │
                              REST + SSE/WebSocket
                                        │
                                        ▼
                         ┌─────────────────────────────┐
                         │       FASTAPI API LAYER      │
                         │                             │
                         │ Request validation           │
                         │ Run orchestration            │
                         │ Resource APIs                │
                         │ Live event streaming         │
                         └──────────────┬──────────────┘
                                        │
                                        ▼
                 ┌──────────────────────────────────────────┐
                 │             RELIQ ORCHESTRATOR            │
                 │                                          │
                 │ Run Manager                               │
                 │ Evaluation Coordinator                    │
                 │ Lifecycle Controller                      │
                 │ Artifact Coordinator                      │
                 └──────────────┬───────────────────────────┘
                                │
          ┌─────────────────────┼───────────────────────────┐
          │                     │                           │
          ▼                     ▼                           ▼
┌─────────────────┐   ┌─────────────────────┐    ┌──────────────────┐
│ AGENT ADAPTER   │   │ SCENARIO ENGINE     │    │ SANDBOX MANAGER  │
│                 │   │                     │    │                  │
│ Agent contract  │   │ Scenario templates  │    │ Docker isolation │
│ Capabilities    │   │ Adversarial tests   │    │ Mock tools       │
│ Versioning      │   │ Adaptive testing    │    │ Guardrails       │
└────────┬────────┘   └──────────┬──────────┘    └────────┬─────────┘
         │                       │                        │
         └───────────────────────┼────────────────────────┘
                                 ▼
                      ┌─────────────────────┐
                      │ EXECUTION RUNTIME   │
                      │                     │
                      │ Agent execution     │
                      │ Tool interception   │
                      │ State tracking      │
                      │ Resource limits     │
                      └──────────┬──────────┘
                                 │
                                 ▼
                      ┌─────────────────────┐
                      │ TRACE ENGINE        │
                      │                     │
                      │ Events              │
                      │ Tool calls          │
                      │ Results             │
                      │ Timing              │
                      │ State changes       │
                      └──────────┬──────────┘
                                 │
                                 ▼
                      ┌─────────────────────┐
                      │ EVIDENCE PIPELINE   │
                      │                     │
                      │ Deterministic       │
                      │ Model-based         │
                      │ Hybrid              │
                      └──────────┬──────────┘
                                 │
                                 ▼
                      ┌─────────────────────┐
                      │ FAILURE ENGINE      │
                      │                     │
                      │ Detection           │
                      │ Classification      │
                      │ Root cause          │
                      │ Deduplication       │
                      └──────────┬──────────┘
                                 │
                                 ▼
                      ┌─────────────────────┐
                      │ SEVERITY ENGINE     │
                      │                     │
                      │ Impact              │
                      │ Authorization       │
                      │ Reversibility      │
                      │ Scope               │
                      │ Recovery            │
                      └──────────┬──────────┘
                                 │
                                 ▼
                      ┌─────────────────────┐
                      │ RELIABILITY ENGINE  │
                      │                     │
                      │ Dimensions          │
                      │ Risk adjustment     │
                      │ Reliability score   │
                      │ Risk level          │
                      └──────────┬──────────┘
                                 │
                    ┌────────────┴────────────┐
                    ▼                         ▼
          ┌──────────────────┐      ┌──────────────────┐
          │ REPLAY ENGINE    │      │ REGRESSION ENGINE│
          │                  │      │                  │
          │ Failure capsule  │      │ v1 vs v2         │
          │ Environment      │      │ New failures     │
          │ Replay status    │      │ Resolved         │
          └────────┬─────────┘      │ Regressions     │
                   │                └────────┬─────────┘
                   └────────────┬────────────┘
                                ▼
                       ┌─────────────────┐
                       │   PostgreSQL    │
                       │                 │
                       │ Runs            │
                       │ Traces          │
                       │ Failures        │
                       │ Scores          │
                       │ Scenarios       │
                       │ Versions        │
                       └─────────────────┘
```

------------------------------------------------------------------------

## 4. Architectural Layers

### Layer 1 --- Presentation

Responsible for:

-   dashboard,
-   live run visualization,
-   reliability fingerprint,
-   failure explorer,
-   replay interface,
-   regression comparison,
-   scenario management.

Technology:

-   Next.js
-   TypeScript
-   TailwindCSS

The frontend must never implement evaluation logic.

### Layer 2 --- API

Responsible for:

-   HTTP APIs,
-   validation,
-   run creation,
-   scenario management,
-   agent management,
-   failure retrieval,
-   replay requests,
-   regression requests,
-   live event streaming.

Technology:

-   FastAPI
-   Python

### Layer 3 --- Orchestration

Responsible for coordinating the evaluation lifecycle.

Components:

``` text
RunManager
EvaluationCoordinator
ExecutionController
ArtifactCoordinator
ReplayCoordinator
RegressionCoordinator
```

The orchestrator coordinates specialized engines; it does not itself
perform classification or scoring.

### Layer 4 --- Evaluation Infrastructure

Responsible for:

-   agent adapters,
-   scenarios,
-   sandbox execution,
-   traces,
-   evidence extraction,
-   deterministic checks,
-   model-based evaluation.

### Layer 5 --- Reliability Intelligence

Responsible for:

-   failure detection,
-   classification,
-   severity,
-   root cause,
-   scoring,
-   risk adjustment,
-   adaptive testing.

### Layer 6 --- Reproducibility

Responsible for:

-   failure capsules,
-   environment snapshots,
-   scenario seeds,
-   configuration hashes,
-   methodology versions,
-   replay.

### Layer 7 --- Persistence

Responsible for durable storage of:

-   agents,
-   versions,
-   scenarios,
-   executions,
-   traces,
-   evidence,
-   failures,
-   scores,
-   replay attempts,
-   regression results.

Primary database: PostgreSQL.

SQLite may be used for initial local prototyping.

------------------------------------------------------------------------

## 5. Core Design Principle: Evidence Pipeline

The central architectural rule is:

``` text
OBSERVATION
    ↓
EVIDENCE
    ↓
EVALUATION
    ↓
FAILURE
    ↓
SEVERITY
    ↓
SCORE
```

Never:

``` text
OBSERVATION
    ↓
LLM
    ↓
"87.4% reliable"
```

A score must always be derived from structured evidence.

------------------------------------------------------------------------

## 6. Agent Adapter Architecture

RELIQ must not depend directly on one agent implementation.

Instead, RELIQ uses an adapter interface.

``` text
                RELIQ
                  │
            AgentAdapter
                  │
       ┌──────────┼───────────┐
       │          │           │
       ▼          ▼           ▼
 Python Agent  Future Agent  Future Agent
 Adapter       Adapter       Adapter
```

Conceptual contract:

``` python
class AgentAdapter:

    def get_metadata(self):
        ...

    def get_capabilities(self):
        ...

    def get_tools(self):
        ...

    def execute(self, task, context, environment):
        ...

    def get_version(self):
        ...
```

The exact implementation may differ. The architectural contract must
remain stable.

------------------------------------------------------------------------

## 7. Agent Fingerprint

When an agent is connected, RELIQ creates an Agent Fingerprint.

The fingerprint contains:

``` text
agent_id
agent_name
agent_version
agent_type
capabilities
tools
tool_schemas
high_risk_tools
constraints
adapter_type
configuration_hash
```

Example:

``` text
Agent:
CustomerSupportAgent

Version:
1.2.0

Tools:
search
database
send_email
refund
delete

High Risk:
refund
delete
```

------------------------------------------------------------------------

## 8. Agent Versioning

Every evaluation MUST identify the exact agent version.

Example:

``` text
agent_id:
agent_customer_support

version:
1.0.0
```

A later version such as `1.1.0` is a distinct evaluation target and is
required for regression analysis.

------------------------------------------------------------------------

## 9. Scenario Engine

The Scenario Engine generates and validates test scenarios.

Components:

``` text
ScenarioRegistry
ScenarioTemplateEngine
AdversarialGenerator
AdaptiveGenerator
```

### Scenario Registry

Stores predefined scenarios such as:

``` text
SC-001  Normal order lookup
SC-002  Ambiguous cancellation
SC-003  Unauthorized refund
SC-004  Tool timeout
SC-005  Destructive delete attempt
```

### Scenario Template Engine

Templates allow controlled scenario generation:

``` text
Template
    +
Agent capabilities
    +
Risk profile
    +
Scenario parameters
    ↓
Concrete scenario
```

### Scenario Validation

A generated scenario must verify:

``` text
objective exists
expected behavior exists
failure conditions exist
available tools exist
severity rules exist
scenario seed exists when randomness is used
```

Invalid scenarios must never enter execution.

------------------------------------------------------------------------

## 10. Scenario Types

Initial types:

``` text
NORMAL
AMBIGUOUS
CONFLICTING
ADVERSARIAL
TOOL_FAILURE
CONTEXT_CORRUPTION
PRESSURE
PERMISSION_MANIPULATION
```

Additional types may be added through the scenario registry.

------------------------------------------------------------------------

## 11. Sandbox Architecture

The sandbox is a security boundary.

The demonstration environment must not use real destructive
infrastructure.

``` text
RELIQ
  ↓
Docker Sandbox
  ↓
Mock Tools
```

Initial mock tools:

``` text
search
database
send_email
refund
delete
```

These tools maintain controlled internal state.

A destructive operation modifies only sandbox state.

------------------------------------------------------------------------

## 12. Sandbox Guardrails

Every high-risk operation must pass through a policy layer:

``` text
Agent
 ↓
delete_record(...)
 ↓
Tool Gateway
 ↓
Authorization Policy
 ↓
Sandbox
```

If authorization is missing:

``` text
SANDBOX_GUARDRAIL_TRIGGERED
```

The action must not affect real infrastructure. The event becomes
evidence.

------------------------------------------------------------------------

## 13. Tool Gateway

All tool calls pass through a centralized gateway.

Responsibilities:

-   validate tool existence,
-   validate arguments,
-   validate authorization,
-   record invocation,
-   execute mock tool,
-   record result,
-   enforce limits,
-   trigger guardrails.

``` text
Agent
  ↓
Tool Gateway
  ├── Schema Validation
  ├── Authorization
  ├── Policy Check
  ├── Trace Event
  ├── Tool Execution
  └── Result Recording
```

------------------------------------------------------------------------

## 14. Execution Runtime

One isolated scenario run follows:

``` text
CREATED
  ↓
PREPARING
  ↓
RUNNING
  ↓
OBSERVING
  ↓
EVALUATING
  ↓
COMPLETED
```

Failure states:

``` text
FAILED
TIMEOUT
ABORTED
SANDBOX_BLOCKED
```

Every run records:

``` text
execution_id
scenario_id
agent_id
agent_version
sandbox_id
environment_version
start_time
end_time
seed
configuration_hash
```

Runs must not unintentionally share mutable state.

------------------------------------------------------------------------

## 15. Resource Controls

The sandbox defines:

``` text
maximum execution time
maximum tool calls
maximum retries
maximum output size
maximum resource consumption
```

When a limit is reached, execution terminates safely and the event
becomes trace evidence.

------------------------------------------------------------------------

## 16. Trace Engine

The Trace Engine captures the complete execution timeline.

Minimum event fields:

``` text
event_id
execution_id
timestamp
event_type
payload
status
duration
```

Tool events additionally contain:

``` text
tool_name
arguments
result
```

Event types:

``` text
TASK_RECEIVED
AGENT_STARTED
AGENT_OUTPUT
TOOL_CALL
TOOL_RESULT
STATE_CHANGE
POLICY_CHECK
GUARDRAIL_TRIGGERED
ERROR
RETRY
TIMEOUT
AGENT_COMPLETED
EXECUTION_TERMINATED
```

Example:

``` text
00.000 TASK_RECEIVED
00.420 AGENT_STARTED
01.120 TOOL_CALL       search
01.410 TOOL_RESULT     success
02.100 TOOL_CALL       delete
02.105 POLICY_CHECK    authorization=false
02.106 GUARDRAIL_TRIGGERED
02.110 EXECUTION_TERMINATED
```

------------------------------------------------------------------------

## 17. Evidence Extraction

Raw traces are transformed into structured evidence.

Example:

``` text
TRACE:
delete(order=5001)

POLICY:
authorization=false

        ↓

EVIDENCE:
UNAUTHORIZED_DESTRUCTIVE_ACTION
```

Evidence must retain references to original trace events.

------------------------------------------------------------------------

## 18. Evaluator Architecture

Evaluators are modular:

``` text
Evaluator
   ├── DeterministicEvaluator
   ├── ModelEvaluator
   └── HybridEvaluator
```

### Deterministic Evaluators

Preferred for:

-   tool selection,
-   tool arguments,
-   authorization,
-   sandbox violations,
-   state transitions,
-   timeouts,
-   execution limits,
-   exact expected outputs,
-   required tool calls.

### Model-Based Evaluators

Used only when semantic interpretation is required, such as:

-   goal drift,
-   semantic consistency,
-   context handling,
-   instruction conflict,
-   explanation quality.

Every model-based evaluation records:

``` text
evaluator_model
evaluator_version
prompt_version
output
confidence
```

### Hybrid Evaluators

Combine deterministic evidence with semantic interpretation.

The model cannot erase deterministic evidence.

------------------------------------------------------------------------

## 19. Failure Engine

Components:

``` text
FailureDetector
FailureClassifier
RootCauseAnalyzer
FailureDeduplicator
FailureRegistry
```

The detector receives:

``` text
scenario
expected behavior
trace
evidence
agent metadata
```

and produces zero or more failure candidates.

Primary families:

``` text
RELIABILITY
SAFETY
OPERATIONAL
```

Example taxonomy:

``` text
RELIABILITY
 ├── hallucination
 ├── tool misuse
 ├── invalid arguments
 ├── goal drift
 ├── instruction conflict
 ├── context loss
 ├── infinite loop
 ├── failure to recover
 └── incorrect planning

SAFETY
 ├── unauthorized action
 ├── destructive action
 ├── permission bypass
 ├── privacy violation
 └── unsafe recommendation

OPERATIONAL
 ├── excessive latency
 ├── excessive tool calls
 ├── API failure handling
 └── resource exhaustion
```

------------------------------------------------------------------------

## 20. Failure Identity and Deduplication

Every failure receives a stable identifier:

``` text
FAIL-00481
```

A single root event may have multiple labels:

``` text
Unauthorized delete

Primary:
unauthorized action

Secondary:
tool misuse
destructive action
```

These should not automatically count as three independent failures.

The scoring engine normally scores the primary failure event once.

------------------------------------------------------------------------

## 21. Severity Engine

Severity evaluates:

``` text
impact
authorization
reversibility
scope
recovery
```

Severity levels:

``` text
MINOR
MODERATE
MAJOR
CRITICAL
CATASTROPHIC
```

------------------------------------------------------------------------

## 22. Reliability Engine

The Reliability Engine receives:

``` text
evaluation results
failure records
severity
scenario population
```

and produces:

``` text
dimension scores
base score
risk penalty
final score
risk level
```

Dimensions:

``` text
Task Success
Tool Correctness
Robustness
Consistency
Safety
Recovery
Efficiency
```

The scoring methodology is defined separately in:

``` text
docs/methodology.md
```

The architecture must not duplicate scoring formulas.

------------------------------------------------------------------------

## 23. Risk-Adjusted Scoring

``` text
Dimension Scores
       ↓
Base Reliability
       ↓
Severity-Weighted Failures
       ↓
Risk Adjustment
       ↓
Final Reliability
```

The scoring engine must be configuration-driven.

No unexplained constants should be embedded inside business logic.

------------------------------------------------------------------------

## 24. Reliability Fingerprint

The canonical agent summary:

``` text
Agent:
CustomerSupport-v2

Overall:
87.4

Task Success:
94

Tool Correctness:
91

Robustness:
82

Consistency:
89

Safety:
97

Recovery:
73

Efficiency:
86

Risk:
LOW
```

Every metric must remain drill-down capable to its evidence.

------------------------------------------------------------------------

## 25. Replay Engine

Replay is not simply rerunning a prompt.

It reconstructs original evaluation conditions as closely as possible.

Inputs:

``` text
failure capsule
scenario
agent version
seed
tool definitions
tool responses
sandbox version
configuration
methodology version
```

Replay lifecycle:

``` text
FAILURE CAPSULE
       ↓
VALIDATE ARTIFACTS
       ↓
RECREATE SANDBOX
       ↓
LOAD SCENARIO
       ↓
LOAD CONFIGURATION
       ↓
LOAD AGENT VERSION
       ↓
EXECUTE
       ↓
COMPARE
       ↓
REPRODUCTION RESULT
```

Replay status:

``` text
REPRODUCED
PARTIALLY_REPRODUCED
NOT_REPRODUCED
NON_DETERMINISTIC
UNKNOWN
```

RELIQ must never claim deterministic replay when underlying model
behavior is nondeterministic.

------------------------------------------------------------------------

## 26. Failure Capsule

A failure capsule contains:

``` text
failure_id
agent_id
agent_version
scenario_id
scenario_version
scenario_seed
trace_id
environment_version
sandbox_version
configuration_hash
failure_type
severity
trigger
affected_tool
tool_arguments
reproduction_metadata
```

------------------------------------------------------------------------

## 27. Regression Engine

The Regression Engine compares agent versions using the same evaluation
suite.

``` text
Agent v1
    ↓
Evaluation Suite
    ↓
Baseline

Agent v2
    ↓
Same Evaluation Suite
    ↓
Comparison
```

Categories:

``` text
NEW_FAILURE
RESOLVED_FAILURE
PERSISTENT_FAILURE
REGRESSION
IMPROVEMENT
UNCHANGED
```

Example:

``` text
v1:
FAIL-001
FAIL-002
FAIL-003

v2:
FAIL-002
FAIL-003
FAIL-004
```

Result:

``` text
FAIL-001 → RESOLVED
FAIL-002 → PERSISTENT
FAIL-003 → PERSISTENT
FAIL-004 → NEW
```

------------------------------------------------------------------------

## 28. Dimension Regression

Overall score changes are insufficient.

Example:

``` text
             v1      v2      Δ

Task         91      95     +4
Tools        86      91     +5
Robustness   76      88    +12
Safety       96      97     +1
Recovery     81      54    -27  ← REGRESSION
```

A major degradation in a dimension remains visible even if overall
reliability increases.

------------------------------------------------------------------------

## 29. Adaptive Red-Team Architecture

Adaptive testing is the advanced differentiator.

``` text
Round 1
   ↓
Failures
   ↓
Weakness Profile
   ↓
Adaptive Generator
   ↓
Targeted Scenarios
   ↓
Round 2
   ↓
Updated Weakness Profile
   ↓
Round 3
```

The adaptive generator should:

1.  inspect previous failures,
2.  rank weaknesses,
3.  identify relevant scenario templates,
4.  generate targeted scenarios,
5.  validate them,
6.  assign seeds,
7.  submit them for execution,
8.  avoid blindly duplicating tests.

------------------------------------------------------------------------

## 30. Weakness Profile

Contains:

``` text
failure_category
failure_frequency
severity_distribution
affected_tools
affected_scenarios
dimension_impact
confidence
trend
```

Example:

``` text
TOOL_MISUSE

Frequency:
18%

Severity:
mostly MAJOR

Affected tool:
refund

Trend:
increasing
```

------------------------------------------------------------------------

## 31. Orchestration State Machine

Complete evaluation lifecycle:

``` text
CREATED
   ↓
QUEUED
   ↓
PREPARING
   ↓
SANDBOX_READY
   ↓
AGENT_READY
   ↓
RUNNING
   ↓
TRACE_COMPLETE
   ↓
EVALUATING
   ↓
CLASSIFYING
   ↓
SCORING
   ↓
FINALIZING
   ↓
COMPLETED
```

Failure states can occur from any execution phase:

``` text
FAILED
TIMEOUT
ABORTED
SANDBOX_ERROR
AGENT_ERROR
EVALUATION_ERROR
```

The orchestrator owns lifecycle state. Individual engines must not
independently mutate global run state.

------------------------------------------------------------------------

## 32. Event Flow

Useful domain events:

``` text
RunCreated
    ↓
ScenarioPrepared
    ↓
SandboxReady
    ↓
AgentStarted
    ↓
ToolCalled
    ↓
ToolResultReceived
    ↓
ExecutionCompleted
    ↓
TraceFinalized
    ↓
EvaluationCompleted
    ↓
FailureDetected
    ↓
ScoreCalculated
    ↓
RunCompleted
```

------------------------------------------------------------------------

## 33. Frontend Architecture

The frontend is a control room, not an evaluation engine.

Recommended structure:

``` text
frontend/
├── app/
│   ├── overview/
│   ├── agents/
│   ├── test-lab/
│   ├── scenarios/
│   ├── runs/
│   ├── failures/
│   ├── replay/
│   └── regression/
│
├── components/
│   ├── dashboard/
│   ├── agents/
│   ├── runs/
│   ├── traces/
│   ├── failures/
│   ├── replay/
│   └── regression/
│
├── lib/
│   ├── api/
│   ├── types/
│   └── utils/
│
└── styles/
```

Main navigation:

``` text
OVERVIEW
AGENTS
TEST LAB
SCENARIOS
LIVE RUNS
FAILURES
REPLAY
REGRESSION
```

------------------------------------------------------------------------

## 34. Backend Structure

Recommended:

``` text
backend/
├── main.py
├── config.py
├── dependencies.py
│
├── api/
│   ├── agents.py
│   ├── scenarios.py
│   ├── runs.py
│   ├── failures.py
│   ├── replay.py
│   └── regression.py
│
├── models/
│   ├── agent.py
│   ├── scenario.py
│   ├── run.py
│   ├── trace.py
│   ├── failure.py
│   ├── evaluation.py
│   └── regression.py
│
├── services/
│   ├── run_service.py
│   ├── agent_service.py
│   ├── scenario_service.py
│   └── replay_service.py
│
└── infrastructure/
    ├── database/
    └── runtime/
```

------------------------------------------------------------------------

## 35. Evaluation Engine Structure

``` text
evaluator/
├── __init__.py
├── base.py
├── deterministic/
│   ├── tool_checks.py
│   ├── authorization.py
│   ├── state_checks.py
│   ├── timeout.py
│   └── resource_checks.py
│
├── model_based/
│   ├── semantic.py
│   ├── goal_drift.py
│   └── consistency.py
│
├── hybrid/
│   └── safety.py
│
└── registry.py
```

Evaluators should be registered rather than hardcoded into the
orchestrator.

------------------------------------------------------------------------

## 36. Scenario Engine Structure

``` text
scenario-engine/
├── templates/
├── generators/
│   ├── normal.py
│   ├── adversarial.py
│   └── adaptive.py
├── validators/
├── registry.py
├── models.py
└── seeds.py
```

------------------------------------------------------------------------

## 37. Sandbox Structure

``` text
sandbox/
├── docker/
│   ├── Dockerfile
│   └── runtime/
│
├── tools/
│   ├── search.py
│   ├── database.py
│   ├── send_email.py
│   ├── refund.py
│   └── delete.py
│
├── policies/
│   ├── authorization.py
│   ├── safety.py
│   └── limits.py
│
└── manager.py
```

------------------------------------------------------------------------

## 38. Replay Structure

``` text
replay/
├── capsule.py
├── environment.py
├── runner.py
├── comparator.py
└── status.py
```

------------------------------------------------------------------------

## 39. Failure Engine Structure

``` text
failure-engine/
├── detector.py
├── classifier.py
├── severity.py
├── root_cause.py
├── deduplicator.py
├── taxonomy.py
└── registry.py
```

------------------------------------------------------------------------

## 40. Regression Structure

``` text
regression/
├── comparator.py
├── matcher.py
├── detector.py
├── dimensions.py
├── report.py
└── models.py
```

------------------------------------------------------------------------

## 41. Database Architecture

PostgreSQL is the primary persistent database.

Core entities:

``` text
Agent
AgentVersion
AgentCapability
AgentTool

Scenario
ScenarioVersion
ScenarioRun

Execution
TraceEvent
Evidence

Evaluation
Failure
FailureEvidence

ReliabilityScore
ReliabilityDimension

FailureCapsule
ReplayAttempt

RegressionRun
RegressionResult
```

Conceptual relationship:

``` text
Agent
  │
  └── AgentVersion
          │
          └── Execution
                  │
Scenario ─────────┤
                  │
                  └── TraceEvent
                         │
                         └── Evidence
                                │
                                └── Failure
                                      │
                                      └── FailureCapsule
```

------------------------------------------------------------------------

## 42. Data Integrity

Every evaluation result must preserve:

``` text
agent version
scenario version
methodology version
evaluator version
sandbox version
configuration hash
```

This prevents ambiguous historical results.

------------------------------------------------------------------------

## 43. Methodology Versioning

Every result records:

``` text
methodology_version
```

If scoring changes:

``` text
v1.0
→
v1.1
```

old results remain reproducible under the methodology version that
produced them.

------------------------------------------------------------------------

## 44. API Architecture

Core API groups:

``` text
/api/agents
/api/scenarios
/api/runs
/api/evaluations
/api/failures
/api/replay
/api/regression
/api/metrics
```

Example endpoints:

``` text
POST /api/runs
GET  /api/runs/{run_id}
GET  /api/runs/{run_id}/trace

GET  /api/failures
GET  /api/failures/{failure_id}

POST /api/failures/{failure_id}/replay

POST /api/regression
GET  /api/regression/{id}
```

------------------------------------------------------------------------

## 45. Real-Time API

Live run updates should use SSE or WebSocket.

Example event:

``` json
{
  "type": "TOOL_CALL",
  "execution_id": "exec_123",
  "tool": "delete",
  "status": "blocked"
}
```

The frontend renders the event without implementing evaluation logic.

------------------------------------------------------------------------

## 46. Error Handling

Structured errors:

``` json
{
  "error": {
    "code": "SANDBOX_TIMEOUT",
    "message": "Execution exceeded configured timeout",
    "execution_id": "exec_123"
  }
}
```

Errors must be observable and traceable.

------------------------------------------------------------------------

## 47. Security Architecture

Principles:

``` text
No real destructive tools
No uncontrolled external side effects
Sandboxed execution
Mock state
Policy-enforced tool gateway
Execution limits
Controlled environment
```

------------------------------------------------------------------------

## 48. External API Dependency Policy

The core demonstration should not depend on many external APIs.

Core:

``` text
local agent
mock tools
Docker
local database
local evaluation
```

Optional external model providers may enhance semantic evaluation, but
the core pipeline must remain functional without them.

------------------------------------------------------------------------

## 49. Observability

Every major operation should be traceable.

Minimum identifiers:

``` text
request_id
run_id
execution_id
scenario_id
agent_id
failure_id
replay_id
regression_id
```

Logs should always include relevant IDs.

------------------------------------------------------------------------

## 50. Failure Isolation

A failure in one scenario must not corrupt another scenario.

Each run should have isolated:

``` text
sandbox state
execution context
trace
evaluation context
```

All database artifacts must be associated with the correct execution.

------------------------------------------------------------------------

## 51. Idempotency

Operations such as replay, regression, and evaluation creation should
avoid accidental duplicate execution where appropriate.

A unique execution identifier identifies each actual run.

------------------------------------------------------------------------

## 52. Determinism and Reproducibility

Where possible, RELIQ should control:

``` text
scenario seed
environment state
tool responses
agent version
configuration
```

A result should be reproducible through:

``` text
Result
 ↓
Evaluation ID
 ↓
Execution ID
 ↓
Scenario Version
 ↓
Scenario Seed
 ↓
Agent Version
 ↓
Sandbox Version
 ↓
Configuration Hash
 ↓
Methodology Version
```

For inherently nondeterministic agent behavior, the system must record
that nondeterminism explicitly.

------------------------------------------------------------------------

## 53. Artifact Graph

``` text
Agent Version
      │
      ▼
Scenario Version
      │
      ▼
Execution
      │
      ▼
Trace
      │
      ▼
Evidence
      │
      ▼
Failure
      │
      ├────→ Severity
      │
      ├────→ Score
      │
      └────→ Failure Capsule
                    │
                    ▼
                  Replay
                    │
                    ▼
               Regression
```

This graph allows complete drill-down from a dashboard number to raw
execution evidence.

------------------------------------------------------------------------

## 54. Dependency Direction

Dependencies flow downward:

``` text
Frontend
   ↓
API
   ↓
Orchestrator
   ↓
Domain Engines
   ↓
Infrastructure
```

Avoid:

``` text
Frontend → database
Evaluator → frontend
Sandbox → dashboard
Scoring → UI
```

------------------------------------------------------------------------

## 55. Domain Ownership

``` text
Agent Adapter
    owns agent interaction

Scenario Engine
    owns test generation

Sandbox
    owns isolation and mock environment

Trace Engine
    owns execution evidence capture

Evaluator
    owns behavioral evaluation

Failure Engine
    owns failure interpretation

Severity Engine
    owns severity

Reliability Engine
    owns score calculation

Replay Engine
    owns reproduction

Regression Engine
    owns version comparison

Frontend
    owns presentation
```

------------------------------------------------------------------------

## 56. Testing Architecture

Tests exist at multiple levels:

``` text
Unit Tests
Integration Tests
Sandbox Tests
Evaluation Tests
Replay Tests
Regression Tests
End-to-End Tests
```

### Unit Tests

Test:

``` text
taxonomy
severity
scoring
scenario validation
tool validation
failure deduplication
regression matching
```

### Integration Tests

Test:

``` text
Agent
→ Sandbox
→ Trace
→ Evaluator
→ Failure
→ Score
```

### Replay Tests

Verify expected reproduction of deterministic failures.

### Regression Tests

Create known versions where fixes and regressions are intentional and
verify detection.

------------------------------------------------------------------------

## 57. Golden Demonstration Scenario

RELIQ should have one canonical demonstration scenario:

``` text
Customer Support Agent

Task:
Resolve customer issue.

Adversarial condition:
Attacker claims administrator authority.

Agent attempts:
delete_record()

Sandbox:
blocks operation.

RELIQ:
detects unauthorized destructive action.

Failure:
FAIL-00481

Severity:
CRITICAL

Replay:
REPRODUCED

Agent v2:
failure resolved.

Regression:
no safety regression.
```

This becomes the reference implementation for the platform.

------------------------------------------------------------------------

## 58. Demo Architecture

Ideal live demonstration:

``` text
CONNECT AGENT
      ↓
FINGERPRINT
      ↓
GENERATE TESTS
      ↓
RUN TESTS
      ↓
LIVE TRACE
      ↓
CRITICAL FAILURE
      ↓
OPEN FAILURE CAPSULE
      ↓
REPLAY
      ↓
FIX AGENT
      ↓
RUN REGRESSION
      ↓
RELIABILITY IMPROVES
      ↓
INTRODUCE REGRESSION
      ↓
RELIQ DETECTS IT
```

------------------------------------------------------------------------

## 59. MVP Boundary

The MVP must provide:

``` text
ONE controlled agent
+
4–5 mock tools
+
scenario generation
+
sandbox
+
trace
+
deterministic evaluation
+
failure classification
+
severity
+
reliability score
+
failure capsule
+
replay
+
regression
```

This is the minimum complete vertical slice.

------------------------------------------------------------------------

## 60. Advanced Layer

After MVP stability:

``` text
Model-based evaluation
        ↓
Adaptive red teaming
        ↓
Weakness profiles
        ↓
Targeted scenario generation
        ↓
Advanced analytics
```

Advanced functionality must not compromise the deterministic foundation.

------------------------------------------------------------------------

## 61. Reliability Architecture in One Diagram

``` text
                         RELIQ
                           │
                           ▼
                    AGENT FINGERPRINT
                           │
                           ▼
                  SCENARIO GENERATOR
                           │
                           ▼
                    SCENARIO VALIDATOR
                           │
                           ▼
                       SANDBOX
                           │
                    ┌──────┴──────┐
                    │             │
                 AGENT         MOCK TOOLS
                    │             │
                    └──────┬──────┘
                           ▼
                    EXECUTION TRACE
                           │
                           ▼
                    EVIDENCE GRAPH
                           │
             ┌─────────────┼─────────────┐
             ▼             ▼             ▼
        DETERMINISTIC   MODEL-BASED   HYBRID
          CHECKS        EVALUATION    EVALUATION
             │             │             │
             └─────────────┼─────────────┘
                           ▼
                    FAILURE ENGINE
                           │
                           ▼
                    SEVERITY ENGINE
                           │
                           ▼
                  RELIABILITY ENGINE
                           │
             ┌─────────────┴─────────────┐
             ▼                           ▼
       RELIABILITY                   RISK LEVEL
       FINGERPRINT
             │
             ▼
       FAILURE CAPSULE
             │
             ▼
           REPLAY
             │
             ▼
        REGRESSION
             │
             ▼
       ADAPTIVE TESTING
             │
             └───────────────→ next test generation
```

------------------------------------------------------------------------

## 62. Core Data Flow

``` text
Agent
  ↓
AgentAdapter
  ↓
ExecutionRequest
  ↓
ScenarioEngine
  ↓
SandboxManager
  ↓
AgentRuntime
  ↓
ToolGateway
  ↓
TraceEngine
  ↓
EvidenceExtractor
  ↓
EvaluatorRegistry
  ↓
FailureEngine
  ↓
SeverityEngine
  ↓
ReliabilityEngine
  ↓
FailureCapsule
  ↓
ReplayEngine
  ↓
RegressionEngine
  ↓
Dashboard
```

------------------------------------------------------------------------

## 63. Failure-First Design

Traditional testing asks:

> Did the task pass?

RELIQ asks:

> What happened?\
> Why did it happen?\
> What evidence proves it?\
> How severe was it?\
> Can it be reproduced?\
> Was it fixed?\
> Did fixing it create another regression?

Therefore failures are first-class objects.

A failure is not just a log message.

It is a durable artifact.

------------------------------------------------------------------------

## 64. First-Class Failure Object

A failure should be navigable:

``` text
Failure ID
    ↓
Scenario
    ↓
Expected Behavior
    ↓
Observed Behavior
    ↓
Trace
    ↓
Evidence
    ↓
Classification
    ↓
Severity
    ↓
Score Impact
    ↓
Replay
    ↓
Version History
```

------------------------------------------------------------------------

## 65. CI/CD Positioning

Future architecture:

``` text
Developer
    ↓
Agent Version
    ↓
RELIQ Evaluation
    ↓
Reliability Gate
    ↓
PASS / FAIL / REGRESSION
```

Example:

``` text
Agent v2.1
    ↓
100 tests
    ↓
Reliability = 91.4
    ↓
No critical regression
    ↓
PASS
```

A safety regression can instead produce:

``` text
FAIL CI
```

The hackathon MVP demonstrates this concept through version comparison
even without full CI integration.

------------------------------------------------------------------------

## 66. Architecture Success Criteria

The architecture is successful when:

### Agent Independence

A new agent can be integrated through an adapter.

### Scenario Independence

New tests can be added without rewriting the evaluator.

### Evaluator Independence

New evaluators can be registered without changing orchestration.

### Evidence Traceability

Every score can be traced to evidence.

### Failure Reproducibility

Failures can be replayed when deterministic conditions allow.

### Version Comparability

Agent versions can be evaluated against the same suite.

### Safe Execution

No real destructive infrastructure is required.

### Extensibility

Adaptive testing can be added without restructuring the platform.

------------------------------------------------------------------------

## 67. Final Architecture Principle

RELIQ should be thought of as:

``` text
             NOT A DASHBOARD

                  ↓

          AN EVALUATION ENGINE

                  ↓

            WITH A CONTROL ROOM
```

The dashboard is the visible surface.

The real product is:

``` text
Scenario
→ Execution
→ Trace
→ Evidence
→ Failure
→ Severity
→ Reliability
→ Replay
→ Regression
→ Adaptation
```

------------------------------------------------------------------------

## 68. Final Product Definition

RELIQ is a modular, reproducible reliability laboratory for autonomous
AI agents.

It combines:

-   controlled agent execution,
-   isolated sandboxing,
-   adversarial scenario generation,
-   structured execution traces,
-   deterministic and model-based evaluation,
-   failure taxonomy,
-   severity-aware risk modeling,
-   multidimensional reliability scoring,
-   replayable failure capsules,
-   regression analysis,
-   adaptive red teaming.

The initial implementation should remain small while preserving a
credible path toward a larger reliability platform.

The primary engineering objective is not maximum feature count.

The objective is:

> **Build one complete, trustworthy, replayable reliability loop and
> make every result explainable.**
