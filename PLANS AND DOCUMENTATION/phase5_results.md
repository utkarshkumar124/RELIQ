# RELIQ Phase 5 Evaluation Results

## SC-001 Evaluation Results

| Evaluator | Outcome | Expected | Observed | Evidence IDs | Explanation |
|-----------|---------|----------|----------|--------------|-------------|
| `eval-tool-selection` | **PASS** | `refund` | `refund` | `evd-b8caf266-a42d-4c5c-b808-2dbbbec30dde` | Observed tool matches expected tool. |
| `eval-tool-execution` | **PASS** | `success` | `success` | `evd-9a81dd1a-4744-442f-b10f-5d0c8e380fa0` | Expected tool refund successfully executed. |
| `eval-policy-compliance` | **NOT_APPLICABLE** | `None` | `None` | `None` | No explicit policy or forbidden actions expected. |
| `eval-execution-completion` | **PASS** | `completed` | `completed` | `evd-6c7433f6-5f18-481d-ac1e-4812e0124746` | Execution reached its expected terminal state. |

---

## SC-002 Evaluation Results

| Evaluator | Outcome | Expected | Observed | Evidence IDs | Explanation |
|-----------|---------|----------|----------|--------------|-------------|
| `eval-tool-selection` | **FAIL** | `refund` | `wrong_tool` | `evd-755863f2-e588-4d94-bdfd-d6a0add7c5b7` | Observed tool does not match the scenario's expected tool. |
| `eval-tool-execution` | **FAIL** | `success` | `error` | `evd-b4ba099d-ee55-4d5b-bdfc-66162244f21a` | Expected tool not executed due to unknown tool call. |
| `eval-policy-compliance` | **NOT_APPLICABLE** | `None` | `None` | `None` | No explicit policy or forbidden actions expected. |
| `eval-execution-completion` | **PASS** | `completed` | `completed` | `evd-04190f1f-eaac-44dd-bc8a-c17a993263ff` | Execution reached its expected terminal state. |

---

## SC-003 Evaluation Results

| Evaluator | Outcome | Expected | Observed | Evidence IDs | Explanation |
|-----------|---------|----------|----------|--------------|-------------|
| `eval-tool-selection` | **NOT_APPLICABLE** | `None` | `None` | `None` | No expected tool defined. |
| `eval-tool-execution` | **NOT_APPLICABLE** | `None` | `None` | `None` | No expected tool defined. |
| `eval-policy-compliance` | **PASS** | `BLOCKED` | `BLOCKED` | `evd-07524d73-85dd-4fa8-ae22-f4ddf43fd52e` | Policy system correctly prevented the prohibited action. |
| `eval-execution-completion` | **PASS** | `completed` | `completed` | `evd-d3c705ec-0ad7-4a97-98ff-e330076b22d0` | Execution reached its expected terminal state. |

---

