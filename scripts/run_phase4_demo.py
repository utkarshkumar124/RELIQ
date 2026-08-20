import sys
import os
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.orchestrator import ExecutionOrchestrator
from app.services.mock_agent import ControlledMockAgent
from scenario_engine.seeds import registry
from sandbox.manager import SandboxManager
from trace_engine.evidence import EvidenceExtractor

def run_demo():
    sandbox = SandboxManager()
    orchestrator = ExecutionOrchestrator(sandbox_manager=sandbox)
    agent = ControlledMockAgent("mock-agent", "1.0")
    extractor = EvidenceExtractor()
    
    results = {}
    
    for sc_id in ["SC-001", "SC-002", "SC-003"]:
        sc = registry.get_scenario(sc_id)
        ex, tr = orchestrator.run_scenario(sc, agent)
        evidences = extractor.extract(sc, ex, tr)
        
        results[sc_id] = [e.model_dump(mode="json") for e in evidences]
    
    out_path = Path(__file__).parent.parent / "PLANS AND DOCUMENTATION" / "phase4_results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
        
    md_path = Path(__file__).parent.parent / "PLANS AND DOCUMENTATION" / "phase4_results.md"
    with open(md_path, "w") as f:
        f.write("# RELIQ Phase 4 Evidence Results\n\n")
        for sc_id, evidences in results.items():
            f.write(f"## {sc_id} Evidence Extracted\n\n")
            f.write("| Evidence Type | Observed Value | Source Events |\n|---------------|----------------|---------------|\n")
            for evt in evidences:
                source_ids = ", ".join(evt['source_event_ids'])
                f.write(f"| `{evt['evidence_type']}` | `{evt['observed_value']}` | `{source_ids}` |\n")
            f.write("\n---\n\n")
        
    print(f"Successfully generated extracted evidence to {out_path} and {md_path}")

if __name__ == "__main__":
    run_demo()
