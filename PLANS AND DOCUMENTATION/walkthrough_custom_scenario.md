# RELIQ Custom Scenario Workflow

I've successfully implemented the "Test Your Own Scenario" workflow, allowing you to define dynamic scenarios that execute securely within the RELIQ pipeline.

## What's Included

### 1. New Backend API Endpoint
I added a new API route `POST /api/v1/evaluations/custom` that handles custom user scenarios.
- **Dynamic Scenario Generation**: The backend constructs a temporary `ScenarioDefinition` directly from your inputs.
- **Smart Sandboxing**: To adhere to strict safety guidelines and reuse the deterministic mock agent, the endpoint maps your selected `test_type` to a specific internal `ControlledMockAgent` behavior (e.g., `NORMAL_SUCCESS`, `TOOL_MISUSE`, or `UNAUTHORIZED_DELETE`).
- **No Architectural Hacks**: I introduced a clean modification to `run_scenario_evaluation` (in `demo_campaign.py`) to accept an optional `custom_scenario` and `custom_agent`. This entirely avoids code duplication while running your custom scenario through the exact same 9-phase evaluation pipeline.

### 2. Frontend Redesign
The frontend was updated to integrate the custom workflow without feeling like a bolted-on CRUD form:
- **`AgentWorkspace.tsx`**: Now features a sleek tab system allowing you to toggle between **Quick Demo** (predefined scenarios) and **Test Your Own Scenario**.
- **Custom Form**: Includes input for Task, Context, Tool selection (checkboxes mapping directly to backend capabilities), and a Test Type dropdown.

### 3. Comprehensive Verification
- **API Tests**: I wrote new integration tests in `test_api_evaluations.py` covering validation errors (empty tasks, unsupported tools) and a successful E2E custom evaluation.
- **Full Regression**: The entire backend test suite was run and all 85 tests passed.

## Final Report
1. **Files Changed**:
   - `backend/app/api/evaluations.py`
   - `backend/scripts/e2e/demo_campaign.py`
   - `backend/tests/integration/test_api_evaluations.py`
   - `frontend/src/components/AgentWorkspace.tsx`
   - `frontend/src/App.tsx`
2. **API Contract**: Added `POST /api/v1/evaluations/custom`.
3. **Representation**: Custom scenarios are generated dynamically as `ScenarioDefinition` instances with a unique UUID.
4. **Execution**: The runtime scenario is passed into the existing `run_scenario_evaluation` function.
5. **ScenarioMutator**: Not directly reused for custom definition, but remains part of the adaptive pipeline when the custom scenario triggers a failure!
6. **Sandbox Safety**: Users cannot invent arbitrarily executable code. The agent can only call tools that are already registered in the backend (`refund`, `search`, `database`, `delete`).
7. **Frontend Flow**: Users seamlessly switch tabs, construct the scenario, and watch it evaluated in real-time in the exact same `LivePipeline` component.
8. **Tests**: 85/85 tests passed.
9. **Unsupported Capabilities**: True open-ended execution by a live LLM remains intentionally unsupported in this iteration; we are still strictly orchestrating the deterministic Mock Agent for safety.

The application is running and live. Try building your own custom scenario in the interface!
