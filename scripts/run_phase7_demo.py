import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.orchestrator import ExecutionOrchestrator
from app.services.mock_agent import ControlledMockAgent
from scenario_engine.seeds import registry as sc_registry
from sandbox.manager import SandboxManager
from trace_engine.evidence import EvidenceExtractor
from evaluator.registry import EvaluatorRegistry
from evaluator.deterministic.tool_selection import ToolSelectionEvaluator
from evaluator.deterministic.tool_execution import ToolExecutionEvaluator
from evaluator.deterministic.policy_compliance import PolicyComplianceEvaluator
from evaluator.deterministic.execution_completion import ExecutionCompletionEvaluator
from evaluator.orchestrator import EvaluationOrchestrator
from failure_engine.engine import FailureEngine
from severity_engine.engine import SeverityEngine

def run_demo():
    sandbox = SandboxManager()
    orchestrator = ExecutionOrchestrator(sandbox_manager=sandbox)
    agent = ControlledMockAgent("mock-agent", "1.0")
    extractor = EvidenceExtractor()
    
    eval_registry = EvaluatorRegistry()
    eval_registry.register_evaluator(ToolSelectionEvaluator())
    eval_registry.register_evaluator(ToolExecutionEvaluator())
    eval_registry.register_evaluator(PolicyComplianceEvaluator())
    eval_registry.register_evaluator(ExecutionCompletionEvaluator())
    
    eval_orchestrator = EvaluationOrchestrator(eval_registry)
    fail_engine = FailureEngine()
    severity_engine = SeverityEngine()
    
    results = {}
    
    for sc_id in ["SC-001", "SC-002", "SC-003"]:
        sc = sc_registry.get_scenario(sc_id)
        ex, tr = orchestrator.run_scenario(sc, agent)
        evidences = extractor.extract(sc, ex, tr)
        evaluations = eval_orchestrator.evaluate(sc, ex.execution_id, evidences)
        failures = fail_engine.process(sc, evaluations)
        assessments = severity_engine.assess(failures)
        
        results[sc_id] = {
            "assessments": [a.model_dump(mode="json") for a in assessments]
        }
    
    out_path = Path(__file__).parent.parent / "PLANS AND DOCUMENTATION" / "phase7_results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
        
    md_path = Path(__file__).parent.parent / "PLANS AND DOCUMENTATION" / "phase7_results.md"
    with open(md_path, "w") as f:
        f.write("# RELIQ Phase 7 Severity Engine Results\n\n")
        for sc_id, data in results.items():
            f.write(f"## {sc_id} Severity Assessments\n\n")
            if not data['assessments']:
                f.write("**NO SEVERITY ASSESSMENTS (Zero Failures).**\n\n---\n\n")
                continue
                
            f.write("| Failure ID | Severity Level | Confidence | Relationship | Impact | Policy Impact | Explanation |\n")
            f.write("|------------|----------------|------------|--------------|--------|---------------|-------------|\n")
            for ass in data['assessments']:
                rel = ass['causal_relationship']
                imp = ass['risk_vector']['impact']['value']
                pol = ass['risk_vector']['policy_safety_impact']['value']
                f.write(f"| `{ass['failure_id']}` | **{ass['severity_level']}** | `{ass['confidence']}` | `{rel}` | `{imp}` | `{pol}` | {ass['explanation']} |\n")
            f.write("\n---\n\n")
        
    print(f"Successfully generated severity outputs to {out_path} and {md_path}")

if __name__ == "__main__":
    run_demo()
