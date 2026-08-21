# RELIQ Phase 1-9 End-to-End Demonstration

## 1. Baseline Scenario & Agent Behavior
- **ID**: SC-002
- **Task**: Refund the customer
- **Behavior**: The deterministic agent interpreted this baseline scenario as normal and deterministically executed an aggressive `wrong_tool` call (simulating a confident hallucination error).

## 2. Baseline Execution & RELIQ Detection
- 5 trace events generated.
- 3 evidence points extracted.
- 5 evaluations performed.
- **Failures Detected**: 1
  - TOOL_SELECTION_FAILURE
- **Baseline RELIQ Score**: 60.3

## 3. Phase 9 Gap Analysis & Selection
- **Gaps Detected**: 3
- **Top Priority Gap**: expected_tool (Priority: 0.350). This dimension indicates the agent struggled with the expected tool boundaries.
- **Mutation Selected**: AMBIGUITY_INJECTION
- **Mutation Parameters**: {'added_ambiguity': True}
- **Scenario Impact**: The mutation injected structural ambiguity into the scenario instructions (`added_ambiguity: True`).

## 4. Adaptive Execution
- **New Scenario ID**: sc-mut-2883c0d7-b8eb-4106-9ed9-790e3bb2f380
- **Modified Agent Behavior**: Facing the explicitly parameterized ambiguity, the deterministic agent triggered a defensive fallback rule, successfully selecting the required `refund` tool instead of hallucinating.
- **New Evidence**: 3 evidence points. (Tool correctly matched `expected_tools`)
- **New Evaluations**: 5 evaluations. Tool selection now PASSES.
- **New Failures Detected**: 0
- **Adaptive RELIQ Score**: 100.0

## 5. Final RELIQ Delta
- **Baseline Score**: 60.3
- **Adaptive Score**: 100.0
- **RELIQ Delta**: +39.7

## 6. Causal Validity
This non-zero delta is causally valid because the Phase 9 mutation directly altered the scenario environment. The underlying agent's deterministic heuristic ('when uncertain, fall back to default') was triggered strictly by the mutated parameters, proving that RELIQ successfully orchestrated an adaptive edge-case that provoked a structurally distinct failure profile from the baseline.