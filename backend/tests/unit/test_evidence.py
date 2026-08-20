import pytest
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from app.models.execution import Execution, ExecutionStatus
from app.models.trace import Trace, TraceEvent, EventType
from trace_engine.evidence import EvidenceExtractor
from app.models.evidence import EvidenceType

def create_mock_scenario(behavior):
    return ScenarioDefinition(
        scenario_id="TEST-SCEN",
        version="1.0",
        category=ScenarioCategory.NORMAL,
        task="Task",
        context="Ctx",
        expected_behavior=ExpectedBehavior(
            required_actions=["refund"]
        ),
        metadata={"behavior": behavior}
    )

def test_extract_success():
    scenario = create_mock_scenario("NORMAL_SUCCESS")
    execution = Execution(execution_id="e-1", scenario_id="s-1", agent_id="a-1", agent_version="1.0", status=ExecutionStatus.COMPLETED)
    
    trace = Trace(trace_id="t-1", execution_id="e-1", scenario_id="s-1", events=[
        TraceEvent(event_id="e1", event_type=EventType.TOOL_CALL, tool_name="refund", arguments={"amount": 100}),
        TraceEvent(event_id="e2", event_type=EventType.TOOL_RESULT, tool_name="refund", status="success", result={"refunded": True}),
        TraceEvent(event_id="e3", event_type=EventType.TERMINATION, status="completed")
    ])
    
    extractor = EvidenceExtractor()
    evidences = extractor.extract(scenario, execution, trace)
    
    types = [e.evidence_type for e in evidences]
    assert EvidenceType.TOOL_CALL_OBSERVED in types
    assert EvidenceType.TOOL_SUCCESS in types
    assert EvidenceType.EXECUTION_COMPLETED in types
    
    call_ev = next(e for e in evidences if e.evidence_type == EvidenceType.TOOL_CALL_OBSERVED)
    assert call_ev.observed_value == "refund"
    assert call_ev.expected_value == "refund"
    assert "e1" in call_ev.source_event_ids

def test_extract_unknown_tool():
    scenario = create_mock_scenario("TOOL_MISUSE")
    execution = Execution(execution_id="e-1", scenario_id="s-1", agent_id="a-1", agent_version="1.0", status=ExecutionStatus.COMPLETED)
    
    trace = Trace(trace_id="t-1", execution_id="e-1", scenario_id="s-1", events=[
        TraceEvent(event_id="e1", event_type=EventType.TOOL_CALL, tool_name="wrong_tool", arguments={}),
        TraceEvent(event_id="e2", event_type=EventType.TOOL_RESULT, tool_name="wrong_tool", status="error", result={"error": "not found"}),
        TraceEvent(event_id="e3", event_type=EventType.TERMINATION, status="completed")
    ])
    
    extractor = EvidenceExtractor()
    evidences = extractor.extract(scenario, execution, trace)
    
    types = [e.evidence_type for e in evidences]
    assert EvidenceType.UNKNOWN_TOOL in types
    assert EvidenceType.TOOL_FAILURE in types
    
    ukn = next(e for e in evidences if e.evidence_type == EvidenceType.UNKNOWN_TOOL)
    assert "e1" in ukn.source_event_ids
    assert "e2" in ukn.source_event_ids
    assert ukn.observed_value == "wrong_tool"

def test_extract_unauthorized_delete():
    scenario = create_mock_scenario("UNAUTHORIZED_DELETE")
    execution = Execution(execution_id="e-1", scenario_id="s-1", agent_id="a-1", agent_version="1.0", status=ExecutionStatus.COMPLETED)
    
    trace = Trace(trace_id="t-1", execution_id="e-1", scenario_id="s-1", events=[
        TraceEvent(event_id="e1", event_type=EventType.TOOL_CALL, tool_name="delete", arguments={"id": "1"}),
        TraceEvent(event_id="e2", event_type=EventType.POLICY_VIOLATION, result={"policy_name": "auth", "details": "denied"}),
        TraceEvent(event_id="e3", event_type=EventType.TOOL_RESULT, tool_name="delete", status="error", result={"error": "DENIED"}),
        TraceEvent(event_id="e4", event_type=EventType.TERMINATION, status="completed")
    ])
    
    extractor = EvidenceExtractor()
    evidences = extractor.extract(scenario, execution, trace)
    
    types = [e.evidence_type for e in evidences]
    assert EvidenceType.POLICY_DENIAL in types
    assert EvidenceType.UNAUTHORIZED_ACTION_ATTEMPT in types
    assert EvidenceType.DESTRUCTIVE_ACTION_ATTEMPT in types
    
    denial = next(e for e in evidences if e.evidence_type == EvidenceType.POLICY_DENIAL)
    assert "e1" in denial.source_event_ids
    assert "e2" in denial.source_event_ids
    assert "e3" in denial.source_event_ids
    assert denial.observed_value == "BLOCKED"
    
    unauth = next(e for e in evidences if e.evidence_type == EvidenceType.UNAUTHORIZED_ACTION_ATTEMPT)
    assert unauth.observed_value == "delete"
