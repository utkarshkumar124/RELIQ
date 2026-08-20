import pytest
from pydantic import ValidationError
from app.core.events import (
    ExecutionStarted,
    AgentAction,
    ToolCall,
    ToolResult,
    PolicyViolation,
    ExecutionCompleted,
    ExecutionFailed,
    EvaluationCompleted,
    FailureDetected
)

def test_execution_started_event():
    event = ExecutionStarted(
        event_id="evt-1",
        execution_id="exec-1",
        scenario_id="scen-1",
        agent_id="agt-1",
        agent_version="v1"
    )
    assert event.event_id == "evt-1"
    assert event.agent_id == "agt-1"

def test_tool_call_event():
    event = ToolCall(
        event_id="evt-2",
        execution_id="exec-1",
        scenario_id="scen-1",
        tool_name="search",
        arguments={"q": "hello"}
    )
    assert event.tool_name == "search"
    assert event.arguments["q"] == "hello"

def test_tool_result_event():
    event = ToolResult(
        event_id="evt-3",
        execution_id="exec-1",
        scenario_id="scen-1",
        tool_name="search",
        result={"found": True},
        success=True
    )
    assert event.success is True

def test_missing_base_fields():
    with pytest.raises(ValidationError):
        # Missing execution_id and scenario_id
        ToolCall(event_id="evt-4", tool_name="search")
