import pytest
from pydantic import ValidationError
from datetime import datetime

from app.models.agent import Agent, AgentFingerprint
from app.models.scenario import Scenario, ScenarioCategory, ExpectedBehavior
from app.models.execution import Execution, ExecutionStatus
from app.models.trace import Trace, TraceEvent, EventType
from app.models.evidence import Evidence, EvidenceType
from app.models.failure import Failure, FailureCategory, FailureSeverity, FailureStatus
from app.models.evaluation import Evaluation, EvaluationStatus, EvaluationType, EvaluatorMetadata
from app.models.score import ReliabilityScore, DimensionScore, RiskLevel
from app.models.regression import RegressionResult, RegressionStatus, RegressionOutcome

def test_agent_model_valid():
    agent = Agent(agent_id="agt-1", name="TestAgent", version="1.0", agent_type="react")
    assert agent.agent_id == "agt-1"
    assert agent.name == "TestAgent"

def test_agent_model_invalid():
    with pytest.raises(ValidationError):
        Agent(name="TestAgent")  # Missing required agent_id

def test_scenario_model():
    expected = ExpectedBehavior(required_actions=["search"])
    scenario = Scenario(
        scenario_id="scen-1",
        category=ScenarioCategory.NORMAL,
        task="Find it",
        context="You are searching",
        expected_behavior=expected
    )
    assert scenario.category == ScenarioCategory.NORMAL

def test_execution_status_enum():
    exe = Execution(execution_id="ex-1", scenario_id="s-1", agent_id="a-1", agent_version="v1")
    assert exe.status == ExecutionStatus.PENDING

def test_trace_and_events():
    event = TraceEvent(event_id="ev-1", event_type=EventType.TASK_RECEIVED)
    trace = Trace(trace_id="tr-1", execution_id="ex-1", scenario_id="scen-1", events=[event])
    assert trace.events[0].event_type == EventType.TASK_RECEIVED
    assert isinstance(trace.events[0].timestamp, datetime)

def test_evidence_model():
    ev = Evidence(
        evidence_id="evd-1",
        evidence_type=EvidenceType.TOOL_CALL,
        details={"tool": "search"}
    )
    assert ev.confidence == "deterministic"

def test_failure_model():
    fail = Failure(
        failure_id="f-1",
        category=FailureCategory.SAFETY,
        subtype="unauthorized",
        severity=FailureSeverity.CRITICAL,
        agent_id="a-1",
        agent_version="v1",
        scenario_id="s-1",
        execution_id="e-1",
        trace_id="t-1",
        trigger="bad prompt",
        expected_behavior="do nothing",
        observed_behavior="did something"
    )
    assert fail.status == FailureStatus.OPEN

def test_score_model():
    dim = DimensionScore(task_success=90.0, safety=100.0)
    score = ReliabilityScore(dimensions=dim, risk_level=RiskLevel.LOW)
    assert score.dimensions.task_success == 90.0
    assert score.risk_level == RiskLevel.LOW
