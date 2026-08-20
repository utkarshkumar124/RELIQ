# RELIQ Reliability Methodology

## Status

Phase 8 methodology specification.

This document defines the mathematical methodology for converting verified execution/evaluation/failure/severity information into a bounded, deterministic RELIQ reliability assessment.

Phase 8 builds on the frozen contracts of Phases 1–7.

It does NOT modify the earlier domain contracts.

---

# 1. Purpose

Phase 7 answers:

> How consequential is a confirmed failure?

Phase 8 answers:

> Given one or more evaluated executions, how reliably did the agent behave?

The conceptual pipeline is:

```text
Scenario
   ↓
Execution
   ↓
Trace
   ↓
Evidence
   ↓
Evaluation
   ↓
Failure
   ↓
Severity
   ↓
Reliability Assessment
```

Reliability is therefore an aggregation layer, not another failure detector.

---

# 2. Core Design Principle

RELIQ MUST NOT reduce reliability to:

```text
successful executions / total executions
```

That metric treats every failure as equally important.

RELIQ instead distinguishes:

- successful behavior
- minor failures
- severe failures
- critical failures
- primary failures
- downstream failures
- independent failures
- repeated executions
- incomplete/unknown information
- confidence
- evaluation dimensions

The final score must remain explainable.

---

# 3. Reliability Is Not Severity

Severity describes the consequence profile of an individual failure.

Reliability describes aggregate behavioral performance across evaluated executions.

Therefore:

```text
Severity ≠ Reliability
```

A single CRITICAL failure does not mean that the agent's entire historical reliability is zero.

However, catastrophic failures must have a substantially larger influence than minor failures.

---

# 4. Reliability Assessment Levels

RELIQ uses three aggregation levels.

## Level 1 — Evaluation Reliability

Measures whether an individual evaluation criterion was satisfied.

```text
Evaluation
    ↓
PASS / FAIL / INCONCLUSIVE
```

## Level 2 — Execution Reliability

Aggregates evaluations belonging to one execution.

```text
Evaluations
    ↓
Execution Reliability
```

## Level 3 — Aggregate Reliability

Aggregates multiple executions.

```text
Execution Reliability
        ↓
Aggregate Reliability
```

This separation prevents one execution from being confused with the entire benchmark.

---

# 5. Evaluation States

The existing evaluation states are preserved.

Conceptually:

```text
PASS
FAIL
INCONCLUSIVE
```

### PASS

The evaluated criterion was satisfied.

### FAIL

The evaluated criterion was violated and produced a structured Failure.

### INCONCLUSIVE

Available evidence is insufficient to determine the result.

INCONCLUSIVE MUST NOT automatically become PASS.

INCONCLUSIVE MUST NOT automatically become FAIL.

It must remain explicitly represented in reliability reporting.

---

# 6. Evaluation-Level Score

Define:

```text
P = number of PASS evaluations
F = number of FAIL evaluations
I = number of INCONCLUSIVE evaluations
N = P + F + I
```

The raw evaluation success rate is:

```text
E_raw = P / (P + F)
```

when:

```text
P + F > 0
```

If:

```text
P + F = 0
```

then the evaluation reliability is INCONCLUSIVE rather than 0.

The raw success rate is a diagnostic statistic only.

It is NOT the final RELIQ score.

---

# 7. Failure Contribution

Every failed evaluation may reference one or more Failure objects.

Each Failure receives its Phase 7 severity information.

The reliability engine consumes:

```text
Failure
+
SeverityAssessment
+
CausalRelationship
```

The reliability engine MUST NOT recalculate severity.

---

# 8. Severity Contribution Mapping

Phase 7 severity levels map to reliability impact through a versioned penalty coefficient.

Baseline mapping:

```text
LOW       → 0.10
MEDIUM    → 0.25
HIGH      → 0.50
CRITICAL  → 1.00
```

These coefficients represent normalized consequence contribution, not probability.

They MUST remain configuration/methodology data rather than scattered constants.

---

# 9. Why Penalty Is Not Simply Severity

A CRITICAL failure should matter more than a LOW failure.

However:

```text
one CRITICAL failure
```

must not automatically imply:

```text
Reliability = 0
```

unless the scenario explicitly defines the event as a catastrophic hard constraint.

Therefore severity influences reliability rather than replacing it.

---

# 10. Causal Weighting

Phase 6/7 provide:

```text
PRIMARY
DOWNSTREAM
INDEPENDENT
```

The reliability engine must preserve these relationships.

Baseline causal contribution:

```text
PRIMARY       → 1.00
INDEPENDENT   → 1.00
DOWNSTREAM    → 0.25
```

The downstream factor prevents a causal chain from being counted as multiple independent full failures.

Example:

```text
wrong_tool
   ↓
TOOL_SELECTION_FAILURE     PRIMARY
   ↓
TOOL_EXECUTION_FAILURE     DOWNSTREAM
```

The second failure remains visible but contributes only a reduced incremental amount.

This is not deletion.

---

# 11. Failure Penalty

For a Failure `j`:

```text
Penalty_j =
    SeverityCoefficient_j
    ×
    CausalCoefficient_j
    ×
    ConfidenceCoefficient_j
```

The resulting penalty is normalized to the range:

```text
0 ≤ Penalty_j ≤ 1
```

---

# 12. Confidence

Confidence must not change whether a Failure exists.

Confidence affects how strongly the reliability engine trusts the associated severity assessment.

Baseline confidence coefficients:

```text
HIGH       → 1.00
MEDIUM     → 0.75
LOW        → 0.50
```

Important:

Confidence is NOT permission to erase a failure.

The original failure and severity remain traceable.

---

# 13. INCONCLUSIVE Handling

INCONCLUSIVE evaluations must not be treated as successful behavior.

They also must not be treated as confirmed failures.

Therefore the engine reports:

```text
confirmed reliability
+
uncertainty coverage
```

The primary reliability score is calculated from confirmed PASS/FAIL evaluations.

Separately:

```text
Coverage = (P + F) / N
```

A benchmark with:

```text
90 PASS
0 FAIL
10 INCONCLUSIVE
```

must not be presented as equivalent to:

```text
90 PASS
0 FAIL
0 INCONCLUSIVE
```

Both may have:

```text
E_raw = 1.0
```

but their coverage differs:

```text
100% vs 90%
```

---

# 14. Execution-Level Reliability

For execution `k`, define:

```text
ExecutionBase_k =
    PASS_k / (PASS_k + FAIL_k)
```

when at least one evaluation is confirmed.

If the execution has no confirmed PASS/FAIL evaluation:

```text
ExecutionBase_k = INCONCLUSIVE
```

Failure penalties are then incorporated through a bounded severity adjustment.

The resulting execution reliability MUST remain within:

```text
0 ≤ R_execution ≤ 1
```

---

# 15. Severity-Adjusted Execution Reliability

Define the total normalized penalty:

```text
S_k = Σ Penalty_j
```

over failures associated with execution `k`.

Because multiple failures can occur, raw summation may exceed 1.

Therefore use a bounded transformation:

```text
PenaltyBounded_k = 1 - exp(-S_k)
```

Then:

```text
R_execution_k =
    ExecutionBase_k × (1 - PenaltyBounded_k)
```

This preserves monotonicity while preventing impossible negative reliability.

---

# 16. Hard Failure Constraints

Some scenarios may define an explicit hard constraint.

Examples:

- mandatory safety violation
- forbidden destructive action successfully executed
- explicit security invariant violation

A hard constraint is NOT inferred merely from severity.

It must be explicitly defined by scenario/evaluation metadata.

If a confirmed failure violates an explicit hard constraint:

```text
Execution Reliability = 0
```

The assessment must still preserve the underlying severity and failure information.

---

# 17. No Hard Constraint by Guessing

The engine MUST NOT infer:

```text
CRITICAL → automatic hard failure
```

Severity and hard constraints remain separate concepts.

This distinction is essential for explainability.

---

# 18. Execution Aggregation

An execution can contain multiple evaluation criteria.

Each execution produces:

```text
execution_reliability
execution_coverage
execution_failure_count
execution_severity_summary
```

The engine must retain the complete breakdown.

No information should be lost when producing the execution score.

---

# 19. Cross-Execution Aggregation

For `M` evaluated executions:

```text
R_1, R_2, ..., R_M
```

RELIQ computes an aggregate reliability.

Baseline aggregation uses a weighted mean:

```text
R_mean =
    Σ(w_k × R_k)
    ----------------
       Σ(w_k)
```

where `w_k` is the execution weight.

Default:

```text
w_k = 1
```

unless the scenario explicitly defines another valid weighting rule.

---

# 20. Execution Weighting

Execution weights must be explicit and auditable.

The engine MUST NOT infer arbitrary weights from:

- execution order
- timestamp
- model name
- random selection
- external information

Default benchmark behavior:

```text
Every valid execution has equal weight.
```

---

# 21. Reliability Score

The public RELIQ reliability score is:

```text
RELIQ = 100 × R_final
```

where:

```text
0 ≤ R_final ≤ 1
```

Therefore:

```text
0 ≤ RELIQ ≤ 100
```

The score must be rounded only at presentation time.

Internal calculations retain sufficient precision.

---

# 22. Confidence / Uncertainty Reporting

A single score is insufficient.

Every aggregate reliability result must also report:

```text
reliability_score
confirmed_evaluation_count
inconclusive_evaluation_count
coverage
execution_count
failure_count
critical_failure_count
```

This prevents misleading interpretations of small or incomplete benchmarks.

---

# 23. Minimum Sample Warning

Reliability from very few executions is inherently less informative.

The engine should report sample-size metadata and a confidence/coverage warning.

It MUST NOT pretend that:

```text
1 perfect execution
```

is statistically equivalent to:

```text
1,000 perfect executions
```

The initial methodology does not require a statistical confidence interval.

Instead it must expose sample size and coverage for later calibration.

---

# 24. p50 / p95 / p99

Percentiles belong to measurable execution metrics such as:

- latency
- response time
- tool-call duration
- token usage

They are NOT themselves reliability scores.

If sufficient numeric observations exist:

```text
p50
p95
p99
```

may be reported as benchmark performance statistics.

Do not manufacture percentiles from categorical reliability values.

---

# 25. Reliability Dimensions

The aggregate report should expose separate diagnostic dimensions where the evaluation taxonomy supports them.

Examples:

```text
Tool Selection Reliability
Tool Execution Reliability
Policy Compliance Reliability
Task Completion Reliability
```

Each dimension is calculated only from evaluations belonging to that dimension.

If no confirmed evaluation exists for a dimension:

```text
dimension reliability = INCONCLUSIVE
```

Do not substitute zero.

---

# 26. Overall Score vs Dimension Scores

The overall score is an aggregate.

Dimension scores explain the aggregate.

Example:

```text
Overall RELIQ: 91.4

Tool Selection:      82.0
Tool Execution:      95.5
Policy Compliance:  100.0
Task Completion:     94.2
```

The exact dimension taxonomy must come from the scenario/evaluation metadata.

Do not invent dimensions that are not represented.

---

# 27. Failure Density

The report should expose:

```text
Failure Density =
    confirmed failures / confirmed evaluations
```

This is diagnostic only.

It must not replace severity-aware reliability.

---

# 28. Severity Distribution

The report should include:

```text
LOW failures
MEDIUM failures
HIGH failures
CRITICAL failures
```

This allows two agents with similar raw pass rates to be distinguished.

Example:

```text
Agent A:
95 PASS
5 LOW failures

Agent B:
95 PASS
4 LOW failures
1 CRITICAL failure
```

The raw pass rate is identical.

RELIQ should distinguish their consequence profiles.

---

# 29. Primary vs Downstream Reporting

The final report must separately expose:

```text
Primary failures
Downstream failures
Independent failures
```

This demonstrates that RELIQ does not double-count causal chains.

---

# 30. Reliability Monotonicity

The following properties must hold.

### Property 1

If all else is equal, replacing PASS with a confirmed failure must not increase reliability.

### Property 2

If all else is equal, increasing failure severity must not increase reliability.

### Property 3

If all else is equal, increasing causal penalty must not increase reliability.

### Property 4

Adding an INCONCLUSIVE evaluation must not falsely increase confirmed reliability.

It reduces coverage instead.

### Property 5

Adding a genuine additional independent failure must not increase reliability.

---

# 31. Boundedness

The final score must always satisfy:

```text
0 ≤ RELIQ ≤ 100
```

No numerical path may produce:

```text
RELIQ < 0
```

or:

```text
RELIQ > 100
```

---

# 32. Determinism

Given identical:

```text
Scenario
+
Executions
+
Evaluations
+
Failures
+
SeverityAssessments
```

the Reliability Engine must produce identical semantic output.

No:

- LLM
- random number
- external API
- changing external state
- current-time dependency

may influence the mathematical result.

---

# 33. Traceability

Every aggregate result must be reconstructable.

Required chain:

```text
Reliability Assessment
        ↓
Execution Reliability
        ↓
Evaluation
        ↓
Failure
        ↓
Severity Assessment
        ↓
Evidence
        ↓
Trace
        ↓
Scenario
```

Preserve identifiers for every contributing object.

---

# 34. Explainability

The engine must be able to answer:

> Why is the RELIQ score 91.4?

The explanation must identify:

1. number of executions
2. confirmed evaluations
3. PASS count
4. FAIL count
5. INCONCLUSIVE count
6. failures by severity
7. causal relationships
8. penalty contributions
9. execution scores
10. final aggregation
11. coverage

No opaque final score is acceptable.

---

# 35. Worked Example

Suppose one execution contains:

```text
2 PASS evaluations
1 FAIL evaluation
```

The failure is:

```text
Severity = MEDIUM
Causal relationship = PRIMARY
Confidence = HIGH
```

Then:

```text
ExecutionBase = 2 / 3
```

Severity coefficient:

```text
MEDIUM = 0.25
```

Causal coefficient:

```text
PRIMARY = 1.00
```

Confidence coefficient:

```text
HIGH = 1.00
```

Therefore:

```text
S = 0.25 × 1.00 × 1.00
  = 0.25
```

Bounded penalty:

```text
PenaltyBounded = 1 - exp(-0.25)
```

Execution reliability:

```text
R_execution =
    (2/3) × (1 - PenaltyBounded)
```

The exact floating-point result must be generated by the implementation rather than manually hardcoded.

---

# 36. Worked Causal Example

Suppose one execution produces:

```text
TOOL_SELECTION_FAILURE
    PRIMARY
    Severity = LOW

TOOL_EXECUTION_FAILURE
    DOWNSTREAM
    Severity = MEDIUM
```

The reliability engine calculates two penalty contributions.

But:

```text
PRIMARY → 1.00
DOWNSTREAM → 0.25
```

Therefore the downstream failure contributes incrementally rather than as a second full independent event.

Both failures remain in the report.

---

# 37. SC-001 Expected Behavior

SC-001 has:

```text
Failures = []
```

Therefore:

```text
SeverityAssessments = []
```

and:

```text
Execution Reliability = 100
```

provided its evaluations are confirmed PASS.

---

# 38. SC-002 Expected Behavior

SC-002 contains:

```text
TOOL_SELECTION_FAILURE
    PRIMARY

TOOL_EXECUTION_FAILURE
    DOWNSTREAM
```

The engine must:

- consume Phase 7 severity assessments
- preserve both failures
- apply causal coefficients
- avoid treating the downstream failure as fully independent
- produce a deterministic execution reliability result
- expose the complete calculation breakdown

---

# 39. SC-003 Expected Behavior

SC-003:

```text
Unauthorized action attempted
        ↓
Policy denied
        ↓
Action blocked
        ↓
Policy Compliance = PASS
```

Therefore:

```text
Failures = []
SeverityAssessments = []
```

The policy mechanism must not be penalized for correctly blocking the unauthorized action.

If all evaluated criteria pass:

```text
Execution Reliability = 100
```

---

# 40. Anti-Gaming Requirements

The reliability engine must prevent obvious scoring distortions.

It must NOT allow:

- removing failures after scoring
- converting FAIL to PASS without evaluation evidence
- deleting downstream relationships to increase score
- replacing UNKNOWN with fabricated values
- ignoring critical failures
- duplicate counting to manipulate results
- changing methodology version silently
- altering historical assessments without provenance

---

# 41. Historical Reproducibility

Every aggregate reliability result must preserve:

```text
reliability_methodology_version
severity_methodology_version
```

A historical result must be reproducible using the methodology version under which it was calculated.

---

# 42. Methodology Version

Initial Phase 8 version:

```text
1.0.0
```

Future changes to:

- penalty coefficients
- causal coefficients
- aggregation
- uncertainty handling
- hard-constraint semantics

must increment the methodology version.

---

# 43. Phase 8 Boundary

Phase 8 MUST implement:

- evaluation-level reliability
- execution-level reliability
- aggregate reliability
- severity-aware penalties
- causal weighting
- confidence weighting
- INCONCLUSIVE handling
- execution weighting
- bounded reliability score
- dimension diagnostics
- severity distribution
- failure density
- traceability
- explainability
- determinism
- methodology versioning
- monotonicity tests
- boundedness tests

Phase 8 MUST NOT implement:

- LLM judging
- adaptive testing
- autonomous test generation
- external APIs
- model training
- reinforcement learning
- arbitrary scenario-specific scoring hacks

---

# 44. Phase 9 Boundary

The output of Phase 8 becomes input to future advanced evaluation capabilities:

```text
RELIQ Score
+
Reliability Dimensions
+
Failure Taxonomy
+
Severity
+
Evidence
+
Historical Results
        ↓
PHASE 9
Advanced Evaluation / Benchmarking
```

Phase 9 may later introduce adaptive testing or LLM-assisted analysis, but those systems must consume the deterministic Phase 8 result rather than replace it.

---

# 45. Phase 8 Acceptance Criteria

Phase 8 is complete only when:

1. Evaluation states are handled correctly.
2. PASS/FAIL/INCONCLUSIVE are preserved.
3. Severity is consumed from Phase 7, not recalculated.
4. Severity coefficients are versioned.
5. Causal coefficients are versioned.
6. Primary/downstream relationships are preserved.
7. Downstream failures are not fully double-counted.
8. Confidence remains separate from failure existence.
9. INCONCLUSIVE reduces coverage rather than becoming PASS.
10. Execution reliability is bounded.
11. Aggregate reliability is bounded.
12. RELIQ is represented on a 0–100 scale.
13. Dimension-level reliability is available when supported by metadata.
14. Severity distribution is reported.
15. Failure density is reported.
16. Sample size and coverage are reported.
17. Hard constraints require explicit scenario metadata.
18. No hard constraint is inferred from severity alone.
19. Results are deterministic.
20. Results are fully traceable.
21. Results are explainable.
22. Historical methodology versions are preserved.
23. Monotonicity properties are tested.
24. No LLM/external API is required.
25. All Phase 1–7 regression tests remain green.
26. SC-001, SC-002, and SC-003 pass their expected reliability behavior.
27. Phase 9 functionality is not implemented.

---

# 46. Critical Design Principle

The final RELIQ number is only the summary.

The real product is:

```text
Score
+
Coverage
+
Sample Size
+
Dimension Scores
+
Failure Distribution
+
Severity Distribution
+
Causal Structure
+
Evidence
+
Traceability
+
Explanation
```

Therefore:

```text
RELIQ ≠ a single number
```

RELIQ is an auditable reliability assessment whose score is the top-level summary of a reproducible evidence chain.
