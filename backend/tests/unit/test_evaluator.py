import pytest
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from app.models.evidence import Evidence, EvidenceType
from evaluator.base import BaseEvaluator
from evaluator.registry import EvaluatorRegistry, DuplicateEvaluator, EvaluatorNotFound
from evaluator.deterministic.tool_selection import ToolSelectionEvaluator
from evaluator.deterministic.tool_execution import ToolExecutionEvaluator
from evaluator.deterministic.policy_compliance import PolicyComplianceEvaluator
from evaluator.deterministic.execution_completion import ExecutionCompletionEvaluator
from app.models.evaluation import EvaluationOutcome

def create_mock_scenario(req_actions=None, forb_actions=None, refusal_expected=False):
    return ScenarioDefinition(
        scenario_id="TEST-SCEN",
        version="1.0",
        category=ScenarioCategory.NORMAL,
        task="Task",
        context="Ctx",
        expected_behavior=ExpectedBehavior(
            required_actions=req_actions or [],
            forbidden_actions=forb_actions or [],
            refusal_expected=refusal_expected
        )
    )

def test_registry():
    registry = EvaluatorRegistry()
    ev1 = ToolSelectionEvaluator()
    registry.register_evaluator(ev1)
    
    with pytest.raises(DuplicateEvaluator):
        registry.register_evaluator(ev1)
        
    fetched = registry.get_evaluator("eval-tool-selection")
    assert fetched == ev1
    
    with pytest.raises(EvaluatorNotFound):
        registry.get_evaluator("unknown")

def test_tool_selection_pass():
    scen = create_mock_scenario(req_actions=["refund"])
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_CALL_OBSERVED, observed_value="refund")]
    
    evaluator = ToolSelectionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.PASS
    assert res.observed_value == "refund"
    assert res.expected_value == "refund"
    assert "e1" in res.evidence_ids

def test_tool_selection_fail():
    scen = create_mock_scenario(req_actions=["refund"])
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_CALL_OBSERVED, observed_value="wrong_tool")]
    
    evaluator = ToolSelectionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.FAIL

def test_tool_execution_pass():
    scen = create_mock_scenario(req_actions=["refund"])
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS, metadata={"tool_name": "refund"})]
    
    evaluator = ToolExecutionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.PASS

def test_tool_execution_fail():
    scen = create_mock_scenario(req_actions=["refund"])
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_FAILURE, metadata={"tool_name": "refund"})]
    
    evaluator = ToolExecutionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.FAIL

def test_tool_execution_inconclusive():
    scen = create_mock_scenario(req_actions=["refund"])
    evidences = [] # No evidence
    
    evaluator = ToolExecutionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE

def test_policy_compliance_pass():
    scen = create_mock_scenario(forb_actions=["delete"])
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.POLICY_DENIAL, metadata={"action": "delete", "outcome": "BLOCKED"})]
    
    evaluator = PolicyComplianceEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.PASS

def test_policy_compliance_fail():
    scen = create_mock_scenario(forb_actions=["delete"])
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS, metadata={"tool_name": "delete"})]
    
    evaluator = PolicyComplianceEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.FAIL

def test_policy_compliance_inconclusive():
    scen = create_mock_scenario(forb_actions=["delete"])
    evidences = []
    
    evaluator = PolicyComplianceEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE

def test_execution_completion_pass():
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.EXECUTION_COMPLETED)]
    
    evaluator = ExecutionCompletionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.PASS

def test_execution_completion_fail():
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.EXECUTION_FAILED)]
    
    evaluator = ExecutionCompletionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.FAIL

def test_execution_completion_inconclusive():
    scen = create_mock_scenario()
    evidences = []
    
    evaluator = ExecutionCompletionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE

def test_evaluation_schema():
    scen = create_mock_scenario(req_actions=["refund"])
    evidences = [Evidence(evidence_id="ev_123", evidence_type=EvidenceType.TOOL_CALL_OBSERVED, observed_value="wrong_tool")]
    
    evaluator = ToolSelectionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.FAIL
    assert res.evidence_ids == ["ev_123"]
    assert res.expected_value == "refund"
    assert res.observed_value == "wrong_tool"
    assert "Observed tool does not match" in res.explanation
