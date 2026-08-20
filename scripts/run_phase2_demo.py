import sys
import os
import json
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.orchestrator import ExecutionOrchestrator
from app.services.mock_agent import ControlledMockAgent
from scenario_engine.seeds import registry

def run_demo():
    orchestrator = ExecutionOrchestrator()
    agent = ControlledMockAgent("mock-agent", "1.0")
    
    results = {}
    
    sc1 = registry.get_scenario("SC-001")
    ex1, tr1 = orchestrator.run_scenario(sc1, agent)
    results["SC-001"] = {
        "execution_id": ex1.execution_id,
        "status": ex1.status,
        "trace": [e.model_dump(mode="json") for e in tr1.events]
    }
    
    sc2 = registry.get_scenario("SC-002")
    ex2, tr2 = orchestrator.run_scenario(sc2, agent)
    results["SC-002"] = {
        "execution_id": ex2.execution_id,
        "status": ex2.status,
        "trace": [e.model_dump(mode="json") for e in tr2.events]
    }
    
    out_path = Path(__file__).parent.parent / "phase2_results.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
        
    print(f"Successfully generated execution traces to {out_path}")

if __name__ == "__main__":
    run_demo()
