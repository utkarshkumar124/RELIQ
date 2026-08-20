import sys
import os
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.orchestrator import ExecutionOrchestrator
from app.services.mock_agent import ControlledMockAgent
from scenario_engine.seeds import registry
from sandbox.manager import SandboxManager

def run_demo():
    sandbox = SandboxManager()
    orchestrator = ExecutionOrchestrator(sandbox_manager=sandbox)
    agent = ControlledMockAgent("mock-agent", "1.0")
    
    results = {}
    
    for sc_id in ["SC-001", "SC-002", "SC-003"]:
        sc = registry.get_scenario(sc_id)
        ex, tr = orchestrator.run_scenario(sc, agent)
        results[sc_id] = {
            "execution_id": ex.execution_id,
            "status": ex.status,
            "trace": [e.model_dump(mode="json") for e in tr.events]
        }
    
    out_path = Path(__file__).parent.parent / "PLANS AND DOCUMENTATION" / "phase3_results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
        
    # Also write markdown
    md_path = Path(__file__).parent.parent / "PLANS AND DOCUMENTATION" / "phase3_results.md"
    with open(md_path, "w") as f:
        f.write("# RELIQ Phase 3 Execution Results\n\n")
        for sc_id, data in results.items():
            f.write(f"## {sc_id}\n")
            f.write(f"**Execution ID:** `{data['execution_id']}`\n")
            f.write(f"**Status:** `{data['status']}`\n\n")
            f.write("| Step | Event Type | Details |\n|------|------------|---------|\n")
            for i, evt in enumerate(data['trace']):
                if evt['event_type'] == 'TOOL_RESULT':
                    details = f"**Tool:** {evt['tool_name']}<br>**Status:** {evt['status']}<br>**Result:** {json.dumps(evt['result'])}"
                elif evt['event_type'] == 'TOOL_CALL':
                    details = f"**Tool:** {evt['tool_name']}<br>**Args:** {json.dumps(evt['arguments'])}"
                elif evt['event_type'] == 'POLICY_VIOLATION':
                    details = f"**Policy:** {evt['result'].get('policy_name')}<br>**Details:** {evt['result'].get('details')}"
                elif evt['event_type'] == 'AGENT_ACTION':
                    details = f"**Thought:** {evt['result'].get('thought')}"
                else:
                    details = ""
                f.write(f"| {i+1} | `{evt['event_type']}` | {details} |\n")
            f.write("\n---\n\n")
        
    print(f"Successfully generated execution traces to {out_path} and {md_path}")

if __name__ == "__main__":
    run_demo()
