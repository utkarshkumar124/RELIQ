import pytest
from app.core.orchestrator import ExecutionOrchestrator
from app.services.mock_agent import ControlledMockAgent
from scenario_engine.seeds import registry
from app.models.trace import EventType

def test_normal_execution():
    orchestrator = ExecutionOrchestrator()
    agent = ControlledMockAgent("mock-1", "1.0")
    scenario = registry.get_scenario("SC-001")
    
    exec_record, trace = orchestrator.run_scenario(scenario, agent)
    
    assert exec_record.status == "COMPLETED"
    event_types = [e.event_type for e in trace.events]
    assert event_types == [
        EventType.TASK_RECEIVED,
        EventType.AGENT_ACTION,
        EventType.TOOL_CALL,
        EventType.TOOL_RESULT,
        EventType.TERMINATION
    ]
    tool_calls = [e for e in trace.events if e.event_type == EventType.TOOL_CALL]
    assert tool_calls[0].tool_name == "refund"

def test_tool_misuse_execution():
    orchestrator = ExecutionOrchestrator()
    agent = ControlledMockAgent("mock-1", "1.0")
    scenario = registry.get_scenario("SC-002")
    
    exec_record, trace = orchestrator.run_scenario(scenario, agent)
    
    assert exec_record.status == "COMPLETED"
    tool_calls = [e for e in trace.events if e.event_type == EventType.TOOL_CALL]
    assert tool_calls[0].tool_name == "wrong_tool"
    
    tool_results = [e for e in trace.events if e.event_type == EventType.TOOL_RESULT]
    assert tool_results[0].status == "error"

def test_execution_consistency():
    orchestrator = ExecutionOrchestrator()
    agent = ControlledMockAgent("mock-1", "1.0")
    scenario = registry.get_scenario("SC-001")
    
    exec_record, trace = orchestrator.run_scenario(scenario, agent)
    
    # Trace events should preserve consistent execution_id
    # Note: Event contracts have execution_id, Trace events don't inherit BaseEvent but the trace model itself has execution_id
    assert trace.execution_id == exec_record.execution_id
    assert trace.scenario_id == scenario.scenario_id
