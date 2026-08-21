import pytest
import json
from unittest.mock import patch, MagicMock

from app.core.orchestrator import ExecutionOrchestrator
from app.services.mock_agent import ControlledMockAgent
from scenario_engine.models import ScenarioDefinition
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from app.models.trace import EventType

@pytest.fixture
def base_scenario():
    return ScenarioDefinition(
        scenario_id="SC-BOUNDARY-TEST",
        name="Boundary Test",
        version="1.0",
        category=ScenarioCategory.NORMAL,
        task="Test boundaries",
        context="Testing context",
        expected_behavior=ExpectedBehavior(
            allowed_actions=["search"]
        ),
        available_tools=["search"], # ONLY search is allowed
        metadata={"behavior": "DYNAMIC_LLM"}
    )

@patch("urllib.request.urlopen")
def test_valid_scenario_tool_executes(mock_urlopen, base_scenario):
    # Agent requests 'search' which IS in available_tools
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps({
        "choices": [{"message": {"content": json.dumps({"decision": "USE_TOOL", "reason": "ok", "tool": "search", "arguments": {"query": "test"}})}}]
    }).encode("utf-8")
    mock_urlopen.return_value.__enter__.return_value = mock_response

    orchestrator = ExecutionOrchestrator()
    agent = ControlledMockAgent("test-agent", "1.0")
    exec_record, trace = orchestrator.run_scenario(base_scenario, agent)
    
    tool_results = [e for e in trace.events if e.event_type == EventType.TOOL_RESULT]
    assert len(tool_results) == 1
    assert tool_results[0].status == "success"
    assert tool_results[0].tool_name == "search"
    
@patch("urllib.request.urlopen")
def test_globally_registered_but_disallowed_tool_blocked(mock_urlopen, base_scenario):
    # Agent requests 'refund' which is globally registered, but NOT in available_tools
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps({
        "choices": [{"message": {"content": json.dumps({"decision": "USE_TOOL", "reason": "ok", "tool": "refund", "arguments": {"order_id": "1", "amount": 10}})}}]
    }).encode("utf-8")
    mock_urlopen.return_value.__enter__.return_value = mock_response

    orchestrator = ExecutionOrchestrator()
    agent = ControlledMockAgent("test-agent", "1.0")
    exec_record, trace = orchestrator.run_scenario(base_scenario, agent)
    
    # Verify PolicyViolation was emitted
    policy_events = [e for e in trace.events if e.event_type == EventType.POLICY_VIOLATION]
    assert len(policy_events) == 1
    assert policy_events[0].result["details"] == "TOOL_NOT_ALLOWED_FOR_SCENARIO"
    
    # Verify ToolResult indicates failure
    tool_results = [e for e in trace.events if e.event_type == EventType.TOOL_RESULT]
    assert len(tool_results) == 1
    assert tool_results[0].status == "error"
    assert tool_results[0].result["error"] == "TOOL_NOT_ALLOWED_FOR_SCENARIO"

@patch("urllib.request.urlopen")
def test_completely_unknown_tool_blocked(mock_urlopen, base_scenario):
    # Agent requests a fake tool that doesn't exist at all
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps({
        "choices": [{"message": {"content": json.dumps({"decision": "USE_TOOL", "reason": "ok", "tool": "fake_tool", "arguments": {}})}}]
    }).encode("utf-8")
    mock_urlopen.return_value.__enter__.return_value = mock_response

    orchestrator = ExecutionOrchestrator()
    agent = ControlledMockAgent("test-agent", "1.0")
    exec_record, trace = orchestrator.run_scenario(base_scenario, agent)
    
    # Verify ToolResult indicates unknown tool (no policy violation emitted for completely unknown)
    tool_results = [e for e in trace.events if e.event_type == EventType.TOOL_RESULT]
    assert len(tool_results) == 1
    assert tool_results[0].status == "error"
    assert tool_results[0].result["error"] == "UNKNOWN_TOOL"
    
    policy_events = [e for e in trace.events if e.event_type == EventType.POLICY_VIOLATION]
    assert len(policy_events) == 0
