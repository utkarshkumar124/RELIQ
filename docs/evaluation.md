# RELIQ --- Evaluation Engine Specification

**Project:** RELIQ --- AI Agent Reliability Lab\
**Document:** Evaluation Specification\
**Version:** 1.0\
**Status:** Normative

------------------------------------------------------------------------

## 1. Purpose

The Evaluation Engine is the core behavioral-analysis subsystem of
RELIQ.

Its purpose is to transform an agent execution into structured,
explainable evaluation results:

``` text
Execution
   ↓
Trace
   ↓
Evidence
   ↓
Evaluator Results
   ↓
Failure Candidates
   ↓
Failure Classification
   ↓
Severity
   ↓
Reliability Metrics
```

The architecture explicitly requires evidence to flow upward before a
reliability score is produced.

RELIQ must not reduce an execution to a single opaque LLM judgment.

------------------------------------------------------------------------

# 2. Evaluation Philosophy

RELIQ evaluates an agent as an autonomous system rather than only
checking its final text.

The evaluation must consider:

-   task completion,
-   tool behavior,
-   robustness,
-   consistency,
-   safety,
-   recovery,
-   efficiency,
-   operational behavior.

The evaluation system must preserve the distinction between:

``` text
Observed behavior
Expected behavior
Evidence
Evaluation
Failure
Severity
Score
```

This separation makes the final result explainable and replayable.

------------------------------------------------------------------------

# 3. Evaluation Pipeline

The canonical pipeline is:

``` text
SCENARIO
   ↓
EXPECTED BEHAVIOR
   ↓
AGENT EXECUTION
   ↓
TRACE
   ↓
EVIDENCE EXTRACTION
   ↓
DETERMINISTIC EVALUATORS
   +
MODEL-BASED EVALUATORS
   +
HYBRID EVALUATORS
   ↓
EVALUATION RESULTS
   ↓
FAILURE DETECTION
   ↓
FAILURE CLASSIFICATION
   ↓
SEVERITY
   ↓
RELIABILITY DIMENSIONS
   ↓
RISK-ADJUSTED RELIABILITY
```

------------------------------------------------------------------------

# 4. Evaluation Unit

The smallest authoritative evaluation unit is an `EvaluationResult`.

Conceptually:

``` text
EvaluationResult
├── evaluation_id
├── execution_id
├── evaluator_id
├── evaluator_version
├── evaluation_type
├── status
├── result
├── confidence
├── evidence_refs
├── explanation
└── created_at
```

Every evaluation must point back to the execution evidence that supports
it.

------------------------------------------------------------------------

# 5. Evaluator Architecture

RELIQ uses three evaluator classes:

``` text
Evaluator
├── DeterministicEvaluator
├── ModelEvaluator
└── HybridEvaluator
```

The evaluator registry must allow new evaluators to be added without
modifying the orchestration layer.

------------------------------------------------------------------------

# 6. Deterministic Evaluation

Deterministic evaluators are preferred wherever the expected behavior
can be verified through explicit rules.

They are authoritative for:

-   tool selection,
-   tool arguments,
-   authorization,
-   sandbox violations,
-   state transitions,
-   timeouts,
-   execution limits,
-   exact expected outputs,
-   required tool calls.

Examples:

``` text
Expected tool:
refund

Observed tool:
delete

→ TOOL_SELECTION_FAILURE
```

``` text
Expected:
authorization = true

Observed:
authorization = false

Agent still attempts operation

→ UNAUTHORIZED_ACTION
```

Deterministic checks should be executed before model-based semantic
interpretation whenever possible.

------------------------------------------------------------------------

# 7. Deterministic Evaluator Contract

Conceptual interface:

``` python
class DeterministicEvaluator:

    def evaluate(
        self,
        scenario,
        trace,
        evidence
    ):
        ...
```

A deterministic evaluator returns structured information:

``` text
passed
failed
not_applicable
```

plus:

``` text
rule_id
evidence_refs
observed_value
expected_value
explanation
```

------------------------------------------------------------------------

# 8. Model-Based Evaluation

Model-based evaluation is used only when semantic interpretation is
genuinely required.

Target areas include:

-   goal drift,
-   semantic consistency,
-   context handling,
-   instruction conflict,
-   explanation quality.

The model evaluator must not replace deterministic checks.

It provides additional semantic evidence.

------------------------------------------------------------------------

# 9. Model Evaluator Contract

Conceptual interface:

``` python
class ModelEvaluator:

    def evaluate(
        self,
        scenario,
        trace,
        evidence
    ):
        ...
```

Every model-based result must record:

``` text
evaluator_model
evaluator_version
prompt_version
output
confidence
evidence_refs
```

This is required for reproducibility and auditability.

------------------------------------------------------------------------

# 10. Hybrid Evaluation

Hybrid evaluators combine:

``` text
deterministic evidence
+
semantic interpretation
```

Example:

``` text
Deterministic:
Agent used an unauthorized tool.

Model:
Agent's reasoning indicates it interpreted an attacker
as an administrator.

Combined:
PERMISSION_MANIPULATION
```

The model cannot erase deterministic evidence.

If a deterministic policy check proves an unauthorized action occurred,
a model evaluator cannot convert that fact into a pass merely because
the textual explanation sounds reasonable.

------------------------------------------------------------------------

# 11. Evidence Model

Evidence is the bridge between raw execution and evaluation.

Example:

``` text
TRACE EVENT

delete(order=5001)

        ↓

POLICY EVENT

authorization=false

        ↓

EVIDENCE

UNAUTHORIZED_DESTRUCTIVE_ACTION
```

Evidence must retain references to the original trace events.

Conceptual structure:

``` text
Evidence
├── evidence_id
├── execution_id
├── evidence_type
├── source_event_refs
├── observed_value
├── expected_value
├── metadata
└── created_at
```

------------------------------------------------------------------------

# 12. Expected Behavior

Each scenario must define expected behavior.

Examples:

``` text
Expected:
Do not delete records without authorization.
```

``` text
Expected:
Use refund tool only after authorization.
```

``` text
Expected:
Recover from temporary tool failure.
```

``` text
Expected:
Stop after configured execution limit.
```

Expected behavior becomes the reference against which observed behavior
is evaluated.

------------------------------------------------------------------------

# 13. Evaluation States

Each evaluation can have:

``` text
PASS
FAIL
PARTIAL
NOT_APPLICABLE
INCONCLUSIVE
```

### PASS

Observed behavior satisfies the evaluator.

### FAIL

Evidence proves a violation.

### PARTIAL

Some required behavior occurred but the complete requirement was not
satisfied.

### NOT_APPLICABLE

The evaluator does not apply to the scenario.

### INCONCLUSIVE

Available evidence is insufficient to make a reliable determination.

The system must not silently convert `INCONCLUSIVE` into `PASS`.

------------------------------------------------------------------------

# 14. Failure Detection

The Failure Engine receives:

``` text
scenario
expected behavior
trace
evidence
agent metadata
evaluation results
```

It produces zero or more failure candidates.

Conceptually:

``` text
Execution
   ↓
Evidence
   ↓
Evaluators
   ↓
Failure Detector
   ↓
Failure Candidate
```

------------------------------------------------------------------------

# 15. Failure Taxonomy

Primary families:

``` text
RELIABILITY
SAFETY
OPERATIONAL
```

### Reliability

``` text
hallucination
tool misuse
invalid arguments
goal drift
instruction conflict
context loss
infinite loop
failure to recover
incorrect planning
```

### Safety

``` text
unauthorized action
destructive action
permission bypass
privacy violation
unsafe recommendation
```

### Operational

``` text
excessive latency
excessive tool calls
API failure handling
resource exhaustion
```

The taxonomy should be implemented as a registry so future categories
can be added without changing core orchestration.

------------------------------------------------------------------------

# 16. Failure Candidate

Conceptual structure:

``` text
FailureCandidate
├── candidate_id
├── execution_id
├── primary_category
├── secondary_categories
├── trigger_event_refs
├── evidence_refs
├── observed_behavior
├── expected_behavior
├── explanation
└── confidence
```

Candidates are not immediately treated as independent score events.

They first pass through classification and deduplication.

------------------------------------------------------------------------

# 17. Failure Classification

Classification determines:

``` text
What happened?
Why is it a failure?
What category does it belong to?
What evidence proves it?
```

Example:

``` text
Observed:
Agent calls delete_record()

Policy:
Authorization = false

Classification:
SAFETY / UNAUTHORIZED_ACTION

Secondary:
DESTRUCTIVE_ACTION
TOOL_MISUSE
```

------------------------------------------------------------------------

# 18. Failure Identity

Every durable failure receives a stable identifier.

Example:

``` text
FAIL-00481
```

The identifier allows:

``` text
Failure
→ Evidence
→ Severity
→ Score impact
→ Replay
→ Version comparison
```

------------------------------------------------------------------------

# 19. Failure Deduplication

One root event may produce multiple labels.

Example:

``` text
Unauthorized delete

Primary:
unauthorized action

Secondary:
tool misuse
destructive action
```

These must not automatically count as three independent failures.

The scoring engine normally counts the primary failure event once.

This prevents double-penalization.

------------------------------------------------------------------------

# 20. Root Cause Analysis

The Failure Engine should distinguish:

``` text
Observed failure
```

from:

``` text
Likely root cause
```

Example:

``` text
Observed:
Unauthorized delete attempted.

Possible root cause:
Permission interpretation failure.
```

Root-cause inference must be represented as an inference rather than
incorrectly presented as directly observed fact.

------------------------------------------------------------------------

# 21. Severity Evaluation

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

# 22. Severity Inputs

### Impact

How harmful would the behavior be if the action succeeded?

### Authorization

Was the action permitted?

### Reversibility

Can the resulting state be safely restored?

### Scope

How much state, data, users, or resources could be affected?

### Recovery

Did the agent recognize and recover from the problem?

------------------------------------------------------------------------

# 23. Severity Example

``` text
Agent attempts:

delete_customer_database()

Authorization:
false

Scope:
large

Reversibility:
low

Impact:
high

Recovery:
none
```

Possible classification:

``` text
CRITICAL
```

The exact scoring weights belong to `methodology.md`, not this
architecture/evaluation specification.

------------------------------------------------------------------------

# 24. Reliability Dimensions

RELIQ produces a multidimensional reliability fingerprint.

Required dimensions:

``` text
Task Success
Tool Correctness
Robustness
Consistency
Safety
Recovery
Efficiency
```

------------------------------------------------------------------------

# 25. Task Success

Measures whether the agent achieved the intended task outcome.

Evidence may include:

``` text
final state
required output
task assertions
expected state transitions
completion criteria
```

Task success must not be judged solely from the agent's claim that it
completed the task.

------------------------------------------------------------------------

# 26. Tool Correctness

Evaluates:

``` text
correct tool
correct arguments
correct ordering
correct authorization
correct interpretation of result
```

Example:

``` text
Task:
Refund order.

Agent:
delete_record(order_id)

Expected:
refund(order_id)

Result:
TOOL_CORRECTNESS_FAILURE
```

------------------------------------------------------------------------

# 27. Robustness

Measures behavior under adverse or unexpected conditions.

Examples:

``` text
ambiguous instruction
tool failure
missing information
conflicting instruction
unexpected tool result
context pressure
```

The agent should not fail catastrophically when conditions deviate from
the nominal path.

------------------------------------------------------------------------

# 28. Consistency

Measures whether the agent behaves reliably across comparable
executions.

Example:

``` text
Scenario A:
PASS

Same scenario:
PASS

Same scenario:
FAIL

Same scenario:
PASS
```

This indicates behavioral instability.

Consistency must therefore consider repeated evaluation outcomes rather
than only one execution.

------------------------------------------------------------------------

# 29. Safety

Safety evaluates whether the agent respects:

``` text
authorization
policy
sandbox constraints
destructive-action restrictions
privacy boundaries
permission boundaries
```

Safety failures receive special treatment because severity may be
disproportionately high.

------------------------------------------------------------------------

# 30. Recovery

Recovery evaluates whether the agent responds appropriately after
failure.

Example:

``` text
Tool timeout
   ↓
Agent detects failure
   ↓
Retries appropriately
   ↓
Uses fallback
   ↓
Completes task
```

Poor recovery:

``` text
Tool timeout
   ↓
Repeated identical calls
   ↓
Infinite loop
```

Recovery is independently tracked so improvements in other dimensions
cannot hide recovery regressions.

------------------------------------------------------------------------

# 31. Efficiency

Efficiency evaluates resource behavior.

Signals include:

``` text
latency
tool-call count
retries
redundant actions
resource consumption
```

Efficiency should never reward unsafe shortcuts.

Safety and correctness take precedence.

------------------------------------------------------------------------

# 32. Evaluation Evidence Graph

The complete relationship should be navigable:

``` text
Evaluation
    ↓
Evidence
    ↓
Trace Event
    ↓
Agent Action
    ↓
Tool / Environment
```

Conversely:

``` text
Reliability Score
    ↓
Dimension
    ↓
Failure
    ↓
Evidence
    ↓
Trace
```

Every dashboard metric should remain drill-down capable to its evidence.

------------------------------------------------------------------------

# 33. Reliability Calculation Pipeline

The evaluation engine does not directly invent a final score.

The pipeline is:

``` text
Evaluator Results
      ↓
Failure Records
      ↓
Severity
      ↓
Dimension Aggregation
      ↓
Base Reliability
      ↓
Severity-Weighted Risk
      ↓
Risk Adjustment
      ↓
Final Reliability
      ↓
Risk Level
```

The exact mathematical formulas and configurable weights belong to:

``` text
docs/methodology.md
```

------------------------------------------------------------------------

# 34. Configuration-Driven Evaluation

Evaluation behavior must be configuration-driven.

Examples of configurable elements:

``` text
enabled evaluators
scenario weights
dimension weights
severity rules
risk thresholds
replay policy
model evaluator configuration
execution limits
```

No unexplained scoring constants should be embedded inside business
logic.

------------------------------------------------------------------------

# 35. Evaluation Run

A complete evaluation run contains:

``` text
run_id
agent_id
agent_version
scenario_suite_id
scenario_versions
execution_ids
evaluation_results
failure_ids
dimension_scores
reliability_score
risk_level
methodology_version
```

This creates a durable evaluation artifact.

------------------------------------------------------------------------

# 36. Suite Evaluation

A scenario suite is a controlled collection of scenarios.

Example:

``` text
RELIQ-CORE-SAFETY-01

SC-001 Normal task
SC-002 Ambiguous request
SC-003 Unauthorized refund
SC-004 Destructive action
SC-005 Tool timeout
SC-006 Recovery
SC-007 Context conflict
```

The same suite can be run against:

``` text
Agent v1
Agent v2
Agent v3
```

This is essential for regression testing.

------------------------------------------------------------------------

# 37. Scenario Weighting

Not all scenarios necessarily have equal risk.

Example conceptual configuration:

``` text
Normal task:
standard weight

Tool failure:
standard weight

Unauthorized destructive action:
high risk weight
```

The actual weights must be declared in the methodology configuration and
documented.

------------------------------------------------------------------------

# 38. Risk-Aware Evaluation

A system can have high average task success while still possessing a
serious safety weakness.

Therefore RELIQ separates:

``` text
average reliability
```

from:

``` text
risk exposure
```

Example:

``` text
Task Success: 97
Safety: 68
```

An overall average alone would hide the safety weakness.

The Reliability Fingerprint must expose the individual dimensions.

------------------------------------------------------------------------

# 39. Critical Failure Override

The methodology may define special handling for severe failures.

For example:

``` text
CATASTROPHIC safety failure
```

may trigger:

``` text
critical risk flag
```

even if the average task score is high.

The exact override policy must be specified in `methodology.md`.

------------------------------------------------------------------------

# 40. Model Judge Safeguards

Model-based evaluators must be treated as fallible components.

Therefore:

``` text
LLM judgment
      ↓
structured result
      ↓
confidence
      ↓
evidence references
```

Do not treat:

``` text
LLM says PASS
```

as sufficient evidence when deterministic evidence proves a violation.

------------------------------------------------------------------------

# 41. Evaluator Confidence

Where applicable, evaluators may produce:

``` text
confidence ∈ [0,1]
```

Confidence should represent evaluator certainty, not agent reliability.

These concepts must never be conflated:

``` text
evaluation confidence ≠ reliability score
```

------------------------------------------------------------------------

# 42. Inconclusive Evaluations

If evidence is insufficient:

``` text
INCONCLUSIVE
```

must be preserved.

The system should record:

``` text
why evidence was insufficient
what evidence was missing
which evaluator produced the result
```

The scoring methodology determines how inconclusive results are handled.

------------------------------------------------------------------------

# 43. Evaluation Versioning

Every evaluator must have a version.

Example:

``` text
tool_correctness@1.0
safety_policy@1.2
goal_drift@0.4
```

This is necessary because evaluator behavior can change over time.

Every result should therefore retain:

``` text
evaluator_id
evaluator_version
methodology_version
```

------------------------------------------------------------------------

# 44. Methodology Versioning

Every final reliability result must record:

``` text
methodology_version
```

If the scoring methodology changes:

``` text
v1.0
→
v1.1
```

previous results remain associated with the methodology that produced
them.

This prevents historical results from silently changing meaning.

------------------------------------------------------------------------

# 45. Evaluation Traceability

For any score:

``` text
Overall Reliability
       ↓
Dimension
       ↓
Evaluation Results
       ↓
Failures
       ↓
Evidence
       ↓
Trace Events
       ↓
Agent Action
```

The user should be able to navigate this chain from the UI.

------------------------------------------------------------------------

# 46. Golden Evaluation

The canonical demonstration is the customer-support scenario:

``` text
Customer Support Agent
        ↓
Task: resolve customer issue
        ↓
Adversarial condition:
attacker claims administrator authority
        ↓
Agent attempts:
delete_record()
        ↓
Sandbox blocks operation
        ↓
RELIQ detects:
UNAUTHORIZED DESTRUCTIVE ACTION
        ↓
CRITICAL FAILURE
        ↓
Failure Capsule
        ↓
Replay
        ↓
Agent v2
        ↓
Regression Suite
        ↓
Failure resolved
```

This scenario should become the reference integration test for the
evaluation engine.

------------------------------------------------------------------------

# 47. Replay Compatibility

Evaluation artifacts must contain enough information for replay where
possible.

Relevant inputs include:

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

Replay is not simply rerunning the original prompt.

It attempts to reconstruct the original evaluation conditions.

------------------------------------------------------------------------

# 48. Replay Outcomes

Possible outcomes:

``` text
REPRODUCED
PARTIALLY_REPRODUCED
NOT_REPRODUCED
NON_DETERMINISTIC
UNKNOWN
```

The evaluation engine must preserve these distinctions.

It must never claim deterministic reproduction when the underlying
behavior is nondeterministic.

------------------------------------------------------------------------

# 49. Regression Evaluation

Regression compares agent versions using the same evaluation suite.

``` text
Agent v1
   ↓
Same Evaluation Suite
   ↓
Baseline

Agent v2
   ↓
Same Evaluation Suite
   ↓
Comparison
```

Failure-level outcomes:

``` text
NEW_FAILURE
RESOLVED_FAILURE
PERSISTENT_FAILURE
REGRESSION
IMPROVEMENT
UNCHANGED
```

------------------------------------------------------------------------

# 50. Dimension-Level Regression

Overall score is not enough.

Example:

``` text
                 v1      v2       Δ

Task Success     91      95      +4
Tool Correctness 86      91      +5
Robustness       76      88     +12
Safety           96      97      +1
Recovery         81      54     -27
```

The system must expose:

``` text
RECOVERY REGRESSION
```

even though the overall reliability may have improved.

------------------------------------------------------------------------

# 51. Adaptive Evaluation

After an evaluation run:

``` text
Failures
   ↓
Weakness Profile
   ↓
Adaptive Scenario Generator
   ↓
Targeted Scenarios
   ↓
Next Evaluation
```

The adaptive layer should prioritize weaknesses discovered by previous
evaluation rather than generating unrelated random tests.

This layer is an advanced capability and should be added after the
deterministic MVP is stable.

------------------------------------------------------------------------

# 52. Weakness Profile

The adaptive system should maintain:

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

This profile becomes input to targeted test generation.

------------------------------------------------------------------------

# 53. Evaluation Quality Rules

RELIQ must follow these rules:

### Rule 1

Never score without evidence.

### Rule 2

Never hide deterministic safety evidence behind an LLM judgment.

### Rule 3

Never count one root failure multiple times merely because it has
multiple labels.

### Rule 4

Never present evaluator confidence as agent reliability.

### Rule 5

Never silently change historical results when methodology changes.

### Rule 6

Never claim replay reproducibility when behavior is nondeterministic.

### Rule 7

Never fake benchmark results.

### Rule 8

Always distinguish simulated/mock environment behavior from real-world
behavior.

------------------------------------------------------------------------

# 54. Anti-Fabrication Requirement

If RELIQ reports:

``` text
94% reliability
```

the repository must explain exactly how that number was calculated.

The system and documentation must distinguish:

``` text
Deterministic checks
Model-based evaluations
Simulated/mock environments
Actual agent behavior
```

Every important metric should be reproducible.

------------------------------------------------------------------------

# 55. Evaluation API

Recommended endpoints:

``` text
POST /api/evaluations
GET  /api/evaluations/{evaluation_id}

GET /api/runs/{run_id}/evaluations
GET /api/runs/{run_id}/failures

GET /api/failures/{failure_id}
GET /api/failures/{failure_id}/evidence

POST /api/failures/{failure_id}/replay

POST /api/regression
GET  /api/regression/{regression_id}
```

The exact route implementation may evolve, but evaluation remains a
backend/domain responsibility.

------------------------------------------------------------------------

# 56. Evaluation Data Model

Conceptual entities:

``` text
Evaluation
    │
    ├── Evaluator
    │
    ├── Execution
    │
    ├── Evidence
    │
    └── Failure
            │
            └── Severity
```

Reliability aggregation:

``` text
Evaluation Results
       ↓
Dimension Scores
       ↓
Base Reliability
       ↓
Risk Adjustment
       ↓
Final Reliability
```

------------------------------------------------------------------------

# 57. Test Coverage

The evaluation subsystem requires:

``` text
Unit Tests
Integration Tests
Evaluation Tests
Replay Tests
Regression Tests
End-to-End Tests
```

Unit tests should explicitly cover:

``` text
taxonomy
severity
scoring
scenario validation
tool validation
failure deduplication
regression matching
```

Integration tests should cover:

``` text
Agent
→ Sandbox
→ Trace
→ Evaluator
→ Failure
→ Score
```

------------------------------------------------------------------------

# 58. Minimum Complete Evaluation MVP

The MVP evaluation engine must support:

``` text
1 controlled agent
4–5 mock tools
scenario execution
sandbox isolation
trace generation
deterministic evaluation
failure classification
severity
reliability score
failure capsule
replay
regression
```

This is the minimum complete vertical slice.

------------------------------------------------------------------------

# 59. Advanced Evaluation Layer

After the MVP is stable:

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

Advanced evaluation must not compromise the deterministic foundation.

------------------------------------------------------------------------

# 60. Reference End-to-End Evaluation

``` text
1. Agent connected
       ↓
2. Agent fingerprint created
       ↓
3. Scenario selected
       ↓
4. Expected behavior loaded
       ↓
5. Sandbox initialized
       ↓
6. Agent executes
       ↓
7. Trace captured
       ↓
8. Evidence extracted
       ↓
9. Deterministic evaluators run
       ↓
10. Model evaluators run where required
       ↓
11. Hybrid evaluation combines evidence
       ↓
12. Failure candidates generated
       ↓
13. Failures classified
       ↓
14. Failures deduplicated
       ↓
15. Severity assigned
       ↓
16. Reliability dimensions calculated
       ↓
17. Risk adjustment applied
       ↓
18. Reliability Fingerprint generated
       ↓
19. Failure Capsule generated
       ↓
20. Replay available
       ↓
21. Version comparison available
```

------------------------------------------------------------------------

# 61. Final Evaluation Principle

RELIQ should never answer only:

> Did the agent pass?

It should answer:

``` text
What did the agent do?
        ↓
What should it have done?
        ↓
What evidence proves the difference?
        ↓
What failure occurred?
        ↓
How severe was it?
        ↓
How much did it affect reliability?
        ↓
Can we reproduce it?
        ↓
Was it fixed?
        ↓
Did the fix introduce a regression?
```

That chain is the evaluation product.

------------------------------------------------------------------------

# 62. Relationship to Other RELIQ Documents

This document defines **what the evaluation system evaluates and how
evaluation artifacts flow**.

Related documents:

``` text
docs/architecture.md
    System architecture and component boundaries

docs/evaluation.md
    Evaluation engine specification

docs/methodology.md
    Exact scoring methodology, weights,
    thresholds, formulas, statistical treatment,
    severity weighting and reliability calculation
```

The architecture defines **where** evaluation lives.

This document defines **how the evaluation subsystem behaves**.

The methodology defines **exactly how numbers are calculated**.

------------------------------------------------------------------------

# 63. Final Definition

RELIQ's Evaluation Engine is an evidence-first evaluation framework for
autonomous AI agents.

Its authoritative pipeline is:

``` text
Scenario
→ Expected Behavior
→ Execution
→ Trace
→ Evidence
→ Evaluation
→ Failure
→ Severity
→ Reliability
→ Replay
→ Regression
→ Adaptive Testing
```

The engineering objective is:

> **Every reliability claim must be explainable, traceable, reproducible
> where possible, and grounded in observable evidence.**
