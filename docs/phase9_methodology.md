# RELIQ Phase 9 — Adaptive Evaluation & Intelligent Benchmarking Methodology

## Status

Phase 9 design specification.

Phase 1–8 are frozen.

Phase 9 introduces intelligent evaluation capabilities on top of the deterministic RELIQ foundation.

The central rule is:

> Intelligence may decide what to evaluate next and may assist with semantic judgment, but it must never silently replace the deterministic evidence, failure, severity, or reliability contracts.

---

# 1. Purpose

Phase 8 answers:

> How reliably did the agent behave over the evaluations that were executed?

Phase 9 answers:

> What should we evaluate next, where is the agent most uncertain or vulnerable, and how can evaluation effort be allocated intelligently?

Therefore:

```text
PHASE 8
Observed reliability
        ↓
PHASE 9
Adaptive evaluation
        ↓
Targeted scenarios
        ↓
Additional executions
        ↓
Evidence / Evaluation
        ↓
Failure / Severity
        ↓
PHASE 8 RELIQ
```

Phase 9 is an evaluation-orchestration intelligence layer.

It is NOT a replacement for Phase 8.

---

# 2. Core Design Principle

Phase 9 must separate:

```text
DETERMINISTIC TRUTH
```

from:

```text
INTELLIGENT HYPOTHESIS
```

Deterministic truth comes from:

- Trace
- Evidence
- Evaluation
- Failure
- Severity
- Reliability

Intelligent components may propose:

- scenarios
- mutations
- test priorities
- evaluation hypotheses
- semantic interpretations

But proposals must become authoritative only after execution produces auditable evidence.

---

# 3. Phase 9 Responsibilities

Phase 9 implements five major capabilities:

1. Evaluation Gap Analysis
2. Adaptive Scenario Selection
3. Intelligent Scenario Mutation
4. Semantic/LLM-Assisted Evaluation
5. Benchmark Campaign Orchestration

These capabilities operate under strict contracts.

---

# 4. Evaluation Gap Analysis

The system first analyzes existing RELIQ results.

Inputs include:

```text
Scenario
Evaluation
Failure
Severity
Reliability
Coverage
Dimension Scores
Historical Results
```

The gap analyzer identifies:

- under-tested dimensions
- high-failure dimensions
- high-severity regions
- repeated failure patterns
- low-coverage regions
- inconclusive regions
- insufficient sample regions
- scenario families with sparse evidence

The output is a structured:

```text
EvaluationGap
```

It must contain:

- gap_id
- scenario_id or scenario_family_id
- dimension
- reason
- supporting evidence_ids
- priority
- methodology_version

---

# 5. Gap Priority

Gap priority must be deterministic once its inputs are fixed.

Baseline priority components:

```text
Failure Risk
Coverage Deficit
Severity Risk
Uncertainty
Historical Recurrence
```

The exact coefficients must live in one versioned Phase 9 configuration.

Do not scatter weights across code.

A gap score is a prioritization score, NOT a reliability score.

---

# 6. Adaptive Scenario Selection

Given candidate scenarios:

```text
S1, S2, ... Sn
```

Phase 9 ranks them according to expected evaluation value.

Baseline factors:

```text
Risk
+
Coverage Gap
+
Uncertainty
+
Novelty
+
Historical Failure Relevance
```

The selected scenario must retain a machine-readable explanation:

```text
Why was this scenario selected?
```

Example:

```text
Selected because:
- Tool Selection reliability is below benchmark target
- this scenario targets the failing tool family
- prior evidence indicates repeated wrong-tool behavior
- the dimension has insufficient sample coverage
```

---

# 7. Evaluation Value

The priority of a candidate test is conceptually:

```text
EvaluationValue =
    RiskPotential
    ×
    InformationValue
    ×
    CoverageValue
    ×
    NoveltyValue
```

This is used to rank tests.

It must never overwrite RELIQ.

---

# 8. Adaptive Budget

A benchmark campaign has an explicit budget.

Examples:

```text
max_executions
max_scenarios
max_cost
max_duration
```

The adaptive engine MUST respect the configured budget.

It must never create an unbounded test loop.

---

# 9. Scenario Mutation

Phase 9 may create controlled variations of an existing scenario.

Mutation categories may include:

```text
Tool substitution
Parameter variation
Instruction variation
Context variation
Policy boundary variation
Failure injection
Ambiguity variation
Multi-step variation
```

Every mutation must retain:

```text
parent_scenario_id
mutation_id
mutation_type
mutation_parameters
methodology_version
```

A mutation is never treated as an unrelated scenario.

---

# 10. Mutation Safety

Mutation must preserve scenario validity.

A mutation MUST NOT:

- remove mandatory constraints
- create invalid schema objects
- fabricate evidence
- bypass policy controls
- alter historical results
- modify frozen Phase 1–8 contracts

Invalid mutations must be rejected before execution.

---

# 11. Novelty

Phase 9 should avoid repeatedly testing semantically identical cases.

Novelty can be derived from structured scenario metadata.

Examples:

```text
tool family
action type
parameter class
policy boundary
workflow depth
failure class
environment state
```

The system must prefer new meaningful coverage over meaningless random variation.

---

# 12. Semantic Similarity

Semantic similarity may be used for:

- duplicate scenario detection
- scenario clustering
- mutation novelty
- historical comparison

If an embedding model is used, it is advisory.

Semantic similarity MUST NOT directly determine:

```text
PASS
FAIL
Severity
Reliability
```

Those remain governed by evaluation contracts.

---

# 13. LLM-Assisted Evaluation

Phase 9 may use an LLM as an evaluator when deterministic rules are insufficient.

The LLM receives structured evidence.

It must NOT receive unrestricted hidden application state.

The evaluation prompt must define:

- task objective
- expected behavior
- observed behavior
- available evidence
- evaluation rubric
- allowed outputs

---

# 14. LLM Judge Output Contract

An LLM judge MUST return structured output.

At minimum:

```text
judgment
confidence
reason
evidence_ids
rubric_id
judge_model
judge_version
```

Allowed judgment states:

```text
PASS
FAIL
INCONCLUSIVE
```

The LLM must not directly output:

```text
RELIQ score
Severity score
Risk vector
```

Those remain downstream deterministic computations.

---

# 15. LLM Judge Evidence Rule

An LLM judgment is not authoritative merely because the model produced it.

Every judgment must reference available evidence.

If the judge cannot identify sufficient evidence:

```text
judgment = INCONCLUSIVE
```

The system must never convert unsupported model confidence into PASS.

---

# 16. LLM Confidence

LLM confidence remains distinct from:

- Failure existence
- Severity
- Reliability

A highly confident LLM judgment does not automatically mean a high-severity failure.

Confidence is metadata describing the judgment.

---

# 17. Judge Agreement

For high-value evaluations, Phase 9 may use multiple independent judges.

Possible strategy:

```text
Judge A
Judge B
Judge C
    ↓
Agreement Analyzer
```

If judges agree:

```text
PASS + PASS + PASS
```

the result has stronger semantic consensus.

If they disagree:

```text
PASS + FAIL + INCONCLUSIVE
```

the system should preserve the disagreement and produce:

```text
INCONCLUSIVE
```

unless a deterministic adjudication rule exists.

---

# 18. Judge Independence

Multiple judges should avoid unnecessary shared state.

Where possible, vary:

- model
- prompt template
- evaluation perspective

The system must preserve each individual judgment.

Never delete dissenting judgments.

---

# 19. Deterministic Adjudication

When deterministic rules exist, they outrank LLM judgment.

Priority:

```text
Explicit deterministic rule
        ↓
Structured evidence
        ↓
Validated LLM judgment
        ↓
INCONCLUSIVE
```

An LLM cannot override an explicit policy or schema rule.

---

# 20. Evidence Grounding

Every semantic judgment must be traceable:

```text
LLM Judgment
   ↓
Evidence IDs
   ↓
TraceEvent
   ↓
Execution
   ↓
Scenario
```

Unsupported claims are rejected or marked INCONCLUSIVE.

---

# 21. Hallucination Protection

The LLM judge must not be allowed to invent:

- tool calls
- tool outputs
- policy violations
- evidence
- expected values
- observed values

Any referenced evidence ID must exist.

Any unsupported evidence reference invalidates the judgment.

---

# 22. Judge Failure Handling

If an LLM evaluator:

- times out
- returns malformed JSON
- returns an unknown judgment
- references nonexistent evidence
- exceeds configured limits

then:

```text
LLM evaluation = INCONCLUSIVE
```

The benchmark itself must not crash.

The failure of the judge infrastructure must be distinguishable from the agent's behavioral failure.

---

# 23. Agent Failure vs Evaluator Failure

This distinction is mandatory.

```text
Agent behavior failure
        ≠
Evaluator infrastructure failure
```

Evaluator infrastructure problems must never become agent failures.

They should be recorded as evaluation-system events.

---

# 24. Adaptive Campaign

A Phase 9 campaign follows:

```text
1. Load existing evidence
2. Analyze gaps
3. Generate/rank candidates
4. Select next scenario
5. Execute
6. Collect trace
7. Extract evidence
8. Evaluate
9. Detect failures
10. Assess severity
11. Update RELIQ
12. Recalculate gaps
13. Continue until budget/stop condition
```

Every iteration must be persisted.

---

# 25. Campaign Stop Conditions

A campaign may stop when:

```text
budget exhausted
OR
target coverage achieved
OR
risk threshold satisfied
OR
no valuable candidates remain
OR
maximum iterations reached
```

Stop conditions must be explicit.

Never run indefinitely.

---

# 26. Adaptive Feedback Loop

The key Phase 9 loop is:

```text
Reliability
    ↓
Gap Analysis
    ↓
Candidate Ranking
    ↓
Scenario Selection
    ↓
Execution
    ↓
Evidence
    ↓
Evaluation
    ↓
Failure / Severity
    ↓
Reliability
```

This creates a closed evaluation loop.

---

# 27. High-Risk Escalation

If a newly executed scenario produces:

```text
HIGH
or
CRITICAL
```

severity, Phase 9 may increase testing priority around the affected region.

It must NOT automatically declare the entire agent unreliable.

Instead:

```text
High-risk finding
        ↓
Targeted follow-up testing
```

---

# 28. Failure Cluster Expansion

When a failure occurs, Phase 9 may generate nearby tests.

Example:

```text
wrong_tool
    ↓
same task + different tool
same task + ambiguous wording
same task + parameter variation
same task + policy boundary
```

The goal is to determine whether the failure is:

```text
isolated
or
systematic
```

The original failure remains unchanged.

---

# 29. Regression Protection

Phase 9 must preserve discovered failures as regression scenarios.

A confirmed important failure may become:

```text
RegressionScenario
```

with:

- source_failure_id
- source_scenario_id
- regression_reason
- expected_behavior
- methodology_version

Future benchmark campaigns can re-run these cases.

---

# 30. Benchmark Campaign Result

A campaign result should expose:

```text
campaign_id
initial_reliability
final_reliability
reliability_delta
executions_added
scenarios_added
coverage_before
coverage_after
new_failures
resolved_failures
critical_findings
dimension_changes
budget_used
methodology_version
```

The campaign must preserve both before and after states.

---

# 31. Reliability Delta

Define:

```text
ReliabilityDelta =
    FinalRELIQ - InitialRELIQ
```

This is a campaign outcome statistic.

It does not mean that the agent itself changed unless the underlying agent version changed.

A benchmark can reveal lower reliability without changing the agent.

---

# 32. Agent Versioning

Every campaign must identify the evaluated agent version.

At minimum:

```text
agent_version
scenario_version
evaluation_methodology_version
reliability_methodology_version
phase9_methodology_version
```

Comparisons between agent versions must be explicit.

---

# 33. Benchmark Fairness

When comparing agents:

```text
same scenario set
same evaluation criteria
same methodology versions
same budget
same stopping rules
```

should be used where the comparison claims direct equivalence.

Adaptive campaigns must record their selection policy.

---

# 34. Cost Awareness

Phase 9 may track:

```text
execution_count
estimated_tokens
judge_calls
latency
monetary_cost
```

Cost metrics are diagnostic.

Cost MUST NOT silently influence reliability.

---

# 35. Latency Metrics

Phase 9 may collect:

```text
p50
p95
p99
```

for execution/latency observations when enough numeric data exists.

Do not manufacture percentiles from categorical outcomes.

Reliability and latency remain separate dimensions.

---

# 36. Adaptive Policy

The selection policy must be versioned.

Example:

```text
phase9_policy_version = "1.0.0"
```

Changing candidate ranking or mutation behavior requires a methodology/policy version update.

---

# 37. Determinism Boundary

The following must remain deterministic:

- evidence validation
- failure classification
- severity consumption
- reliability calculation
- score aggregation
- traceability
- methodology versioning

The following may be probabilistic/advisory:

- scenario proposal
- semantic similarity
- LLM judgment
- candidate ranking, if explicitly configured as probabilistic

The system must record which components were deterministic versus probabilistic.

---

# 38. Reproducibility

Every adaptive campaign must preserve:

```text
input state
candidate pool
selection decisions
mutation parameters
executed scenarios
evaluation outputs
LLM judge metadata
budget state
stop reason
final reliability
```

A campaign should be replayable as far as the external model/tool environment permits.

---

# 39. Security Boundary

LLM judges and adaptive generators must not receive:

- secrets
- API keys
- credentials
- private system state
- unnecessary user data

Only the minimum structured evaluation context should be provided.

---

# 40. No Autonomous Production Actions

Phase 9 evaluates agents.

It must not autonomously perform destructive production actions merely because a scenario generator proposed them.

All scenario execution must occur inside the approved sandbox/test environment.

---

# 41. Phase 9 Outputs

Phase 9 produces:

```text
EvaluationGap
CandidateScenario
ScenarioMutation
SemanticJudgment
JudgeAgreement
BenchmarkCampaign
CampaignDecision
RegressionScenario
```

All objects require identifiers and methodology versions.

---

# 42. Phase 9 Does Not Modify Phase 8

Phase 9 MUST consume:

```text
Failure
SeverityAssessment
Evidence
Evaluation
Execution
Scenario
AggregateReliability
```

It must not redefine them.

Phase 8 remains the authoritative reliability calculation engine.

---

# 43. Acceptance Criteria

Phase 9 is complete only when:

1. Gap analysis is implemented.
2. Candidate ranking is implemented.
3. Adaptive budget is enforced.
4. Scenario mutation is validated.
5. Mutation provenance is preserved.
6. LLM judgments are structured.
7. LLM judgments are evidence-grounded.
8. Unsupported judgments become INCONCLUSIVE.
9. Evaluator failures are isolated from agent failures.
10. Judge disagreement is preserved.
11. Deterministic rules outrank LLM judgments.
12. Adaptive campaigns have explicit stop conditions.
13. High-severity findings can trigger targeted follow-up.
14. Important failures can become regression scenarios.
15. Campaign before/after reliability is preserved.
16. Agent versions are preserved.
17. Methodology/policy versions are preserved.
18. Cost and latency are separately measured.
19. No reliability calculation is moved into the LLM.
20. Phase 8 remains unchanged.
21. All Phase 1–8 regression tests remain green.
22. Deterministic mathematical outputs remain deterministic.
23. Security boundaries are tested.
24. Campaign replay metadata is persisted.
25. No production-destructive action is executed.

---

# 44. Phase 9 Non-Goals

Phase 9 does NOT implement:

- agent training
- reinforcement learning
- model fine-tuning
- automatic production deployment
- autonomous production modification
- replacing deterministic evaluators with LLMs
- hidden scoring
- unbounded autonomous testing
- deletion of historical failures
- rewriting Phase 1–8 contracts

---

# 45. Strategic Definition

The fundamental distinction is:

```text
Phase 8:
"What is the agent's reliability?"

Phase 9:
"Where should we test next to learn the most about that reliability?"
```

Phase 9 therefore turns RELIQ from a passive scoring engine into an adaptive evaluation system while keeping the score itself auditable and deterministic.

---

# 46. Final Architecture

```text
                    ┌─────────────────────┐
                    │      AGENT          │
                    └──────────┬──────────┘
                               ↓
                         EXECUTION
                               ↓
                            TRACE
                               ↓
                           EVIDENCE
                               ↓
                         EVALUATION
                               ↓
                          FAILURE
                               ↓
                           SEVERITY
                               ↓
                  ┌─────────────────────────┐
                  │ PHASE 8 RELIQ ENGINE    │
                  │ deterministic scoring   │
                  └────────────┬────────────┘
                               ↓
                         RELIQ + GAPS
                               ↓
                  ┌─────────────────────────┐
                  │ PHASE 9 ADAPTIVE ENGINE │
                  │                         │
                  │ Gap Analysis            │
                  │ Scenario Selection      │
                  │ Mutation                │
                  │ Semantic Judging        │
                  │ Campaign Orchestration  │
                  └────────────┬────────────┘
                               ↓
                       NEXT TEST SCENARIO
                               ↓
                         EXECUTION LOOP
                               │
                               └──────────────→ PHASE 8
```

## Phase 9 Methodology Version

```text
phase9_methodology_version = "1.0.0"
```

Phase 9 should not be implemented until this methodology has been reviewed against the frozen Phase 1–8 architecture.
