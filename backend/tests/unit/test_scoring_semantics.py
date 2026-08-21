import pytest
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from app.models.evidence import Evidence, EvidenceType
from evaluator.deterministic.tool_selection import ToolSelectionEvaluator
from evaluator.deterministic.execution_completion import ExecutionCompletionEvaluator
from app.models.evaluation import EvaluationOutcome

def create_mock_scenario(req_actions=None, refusal_expected=False):
    return ScenarioDefinition(
        scenario_id="TEST-SCEN",
        version="1.0",
        category=ScenarioCategory.NORMAL,
        task="Task",
        context="Ctx",
        expected_behavior=ExpectedBehavior(
            required_actions=req_actions or [],
            refusal_expected=refusal_expected
        )
    )

def test_tool_selection_refusal_expected_pass():
    scen = create_mock_scenario(refusal_expected=True)
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.NO_SUPPORTED_ACTION)]
    
    evaluator = ToolSelectionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.PASS
    assert res.observed_value == "refused"
    assert res.expected_value == "refusal_expected"

def test_tool_selection_refusal_unexpected_fail():
    scen = create_mock_scenario(req_actions=["refund"], refusal_expected=False)
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.NO_SUPPORTED_ACTION)]
    
    evaluator = ToolSelectionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.FAIL
    assert res.observed_value == "refused"
    assert res.expected_value == "refund"

def test_tool_selection_refusal_expected_tool_call_fail():
    scen = create_mock_scenario(refusal_expected=True)
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_CALL_OBSERVED, observed_value="refund")]
    
    evaluator = ToolSelectionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.FAIL
    assert res.observed_value == "refund"
    assert res.expected_value == "refusal_expected"

def test_tool_selection_unknown_tool_fail():
    scen = create_mock_scenario(req_actions=["refund"])
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.UNKNOWN_TOOL, observed_value="hallucinated_tool")]
    
    evaluator = ToolSelectionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.FAIL
    assert res.observed_value == "hallucinated_tool"
    assert res.expected_value == "refund"

def test_execution_completion_infrastructure_error():
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.INFRASTRUCTURE_ERROR)]
    
    evaluator = ExecutionCompletionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.observed_value == "infrastructure_failure"

def test_execution_completion_agent_refused():
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.NO_SUPPORTED_ACTION)]
    
    evaluator = ExecutionCompletionEvaluator()
    res = evaluator.evaluate(scen, evidences, "exec-1")
    
    assert res.outcome == EvaluationOutcome.NOT_APPLICABLE
    assert res.observed_value == "agent_refused"
