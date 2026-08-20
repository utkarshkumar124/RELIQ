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
from reliability_engine.engine import ReliabilityEngine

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
    reliq_engine = ReliabilityEngine()
    
    results = {}
    
    for sc_id in ["SC-001", "SC-002", "SC-003"]:
        sc = sc_registry.get_scenario(sc_id)
        ex, tr = orchestrator.run_scenario(sc, agent)
        evidences = extractor.extract(sc, ex, tr)
        evaluations = eval_orchestrator.evaluate(sc, ex.execution_id, evidences)
        failures = fail_engine.process(sc, evaluations)
        assessments = severity_engine.assess(failures)
        
        # Calculate execution reliability
        ex_rel = reliq_engine.calculate_execution(ex.execution_id, sc_id, evaluations, failures, assessments)
        
        # Calculate aggregate reliability (using single execution)
        agg_rel = reliq_engine.aggregate([ex_rel])
        
        results[sc_id] = {
            "aggregate_reliability": agg_rel.model_dump(mode="json")
        }
    
    out_path = Path(__file__).parent.parent / "PLANS AND DOCUMENTATION" / "phase8_results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
        
    md_path = Path(__file__).parent.parent / "PLANS AND DOCUMENTATION" / "phase8_results.md"
    with open(md_path, "w") as f:
        f.write("# RELIQ Phase 8 Reliability Engine Results\n\n")
        for sc_id, data in results.items():
            agg = data['aggregate_reliability']
            f.write(f"## {sc_id} Reliability Assessment\n\n")
            
            f.write(f"**RELIQ Score:** `{agg['reliq_score']}`\n")
            f.write(f"**Coverage:** `{agg['total_metrics']['coverage']*100:.1f}%`\n")
            f.write(f"**PASS:** `{agg['total_metrics']['p_count']}`, **FAIL:** `{agg['total_metrics']['f_count']}`, **INC:** `{agg['total_metrics']['i_count']}`\n")
            f.write(f"**Methodology:** `{agg['reliability_methodology_version']}`\n\n")
            
            f.write("### Explanation\n")
            f.write(f"{agg['explanation']}\n\n")
            
            f.write("### Dimension Scores\n")
            for dim in agg['dimension_scores']:
                f.write(f"- `{dim['dimension_name']}`: `{dim['reliability_score']}`\n")
            f.write("\n---\n\n")
        
    print(f"Successfully generated reliability outputs to {out_path} and {md_path}")

if __name__ == "__main__":
    run_demo()
