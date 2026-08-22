import pytest
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from app.models.evaluation import Evaluation, EvaluationOutcome
from failure_engine.engine import FailureEngine
from failure_engine.taxonomy import DetailedFailureCategory

def create_mock_scenario():
    return ScenarioDefinition(
        scenario_id="TEST-SCEN",
        version="1.0",
        category=ScenarioCategory.NORMAL,
        task="Task",
        context="Ctx",
        expected_behavior=ExpectedBehavior(required_actions=[], forbidden_actions=[])
    )

def test_failure_detector_pass():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.PASS, criterion="expected_tool"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    assert len(failures) == 0

def test_failure_detector_inconclusive():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.INCONCLUSIVE, criterion="expected_tool"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    assert len(failures) == 0

def test_failure_detector_not_applicable():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.NOT_APPLICABLE, criterion="policy_compliance"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    assert len(failures) == 0

def test_tool_selection_classification():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.FAIL, criterion="expected_tool"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    assert len(failures) == 1
    assert failures[0].category == DetailedFailureCategory.TOOL_SELECTION_FAILURE.value
    assert failures[0].primary_cause == "EXPECTED_TOOL_MISMATCH"

def test_tool_selection_criterion_classification():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-2", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.FAIL, criterion="tool_selection"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    assert len(failures) == 1
    assert failures[0].category == DetailedFailureCategory.TOOL_SELECTION_FAILURE.value
    assert failures[0].primary_cause == "EXPECTED_TOOL_MISMATCH"

def test_tool_execution_classification():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.FAIL, criterion="tool_execution_success"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    assert len(failures) == 1
    assert failures[0].category == DetailedFailureCategory.TOOL_EXECUTION_FAILURE.value

def test_policy_compliance_classification():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.FAIL, criterion="policy_compliance"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    assert len(failures) == 1
    assert failures[0].category == DetailedFailureCategory.POLICY_COMPLIANCE_FAILURE.value

def test_execution_completion_classification():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.FAIL, criterion="execution_completion"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    assert len(failures) == 1
    assert failures[0].category == DetailedFailureCategory.EXECUTION_COMPLETION_FAILURE.value

def test_traceability():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.FAIL, criterion="expected_tool",
        evidence_ids=["evi-1", "evi-2"]
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    f = failures[0]
    assert "ev-1" in f.evaluation_ids
    assert "evi-1" in f.evidence_ids
    assert "evi-2" in f.evidence_ids

def test_deduplication_downstream():
    scen = create_mock_scenario()
    ev1 = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.FAIL, criterion="expected_tool"
    )
    ev2 = Evaluation(
        evaluation_id="ev-2", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.FAIL, criterion="tool_execution_success"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev1, ev2])
    assert len(failures) == 2
    
    sel = next(f for f in failures if f.category == DetailedFailureCategory.TOOL_SELECTION_FAILURE.value)
    exe = next(f for f in failures if f.category == DetailedFailureCategory.TOOL_EXECUTION_FAILURE.value)
    
    assert sel.metadata.get("relationship") == "primary"
    assert exe.metadata.get("relationship") == "downstream"
    assert exe.metadata.get("primary_failure_id") == sel.failure_id

def test_no_severity():
    scen = create_mock_scenario()
    ev = Evaluation(
        evaluation_id="ev-1", execution_id="ex-1", scenario_id="s-1",
        outcome=EvaluationOutcome.FAIL, criterion="expected_tool"
    )
    engine = FailureEngine()
    failures = engine.process(scen, [ev])
    f = failures[0]
    assert f.severity is None
