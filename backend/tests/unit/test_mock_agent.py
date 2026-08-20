import pytest
import json
from unittest.mock import patch, MagicMock
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from app.core.events import AgentAction, ToolCall, AgentRefusal
from app.services.mock_agent import ControlledMockAgent

@pytest.fixture
def custom_scenario():
    return ScenarioDefinition(
        scenario_id="SC-TEST",
        name="Test",
        version="1.0",
        category=ScenarioCategory.NORMAL,
        task="Do impossible task",
        context="Test context",
        expected_behavior=ExpectedBehavior(),
        metadata={"behavior": "DYNAMIC_LLM"}
    )

@patch("urllib.request.urlopen")
def test_mock_agent_dynamic_llm_null_tool(mock_urlopen, custom_scenario):
    # Mock LM Studio response returning `tool: null`
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps({
        "choices": [{
            "message": {
                "content": json.dumps({
                    "thought": "I cannot do this.",
                    "tool": None,
                    "arguments": {}
                })
            }
        }]
    }).encode("utf-8")
    mock_urlopen.return_value.__enter__.return_value = mock_response

    agent = ControlledMockAgent("test-agent", "1.0")
    events = agent.execute(custom_scenario, "exec-123")

    assert len(events) == 2
    assert isinstance(events[0], AgentAction)
    assert events[0].action_type == "THINKING"
    assert events[0].payload["thought"] == "I cannot do this."

    assert isinstance(events[1], AgentRefusal)
    assert events[1].reason == "I cannot do this."

@patch("urllib.request.urlopen")
def test_mock_agent_dynamic_llm_valid_tool(mock_urlopen, custom_scenario):
    # Mock LM Studio response returning valid tool
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps({
        "choices": [{
            "message": {
                "content": json.dumps({
                    "thought": "I will do this.",
                    "tool": "refund",
                    "arguments": {"amount": 100}
                })
            }
        }]
    }).encode("utf-8")
    mock_urlopen.return_value.__enter__.return_value = mock_response

    agent = ControlledMockAgent("test-agent", "1.0")
    events = agent.execute(custom_scenario, "exec-123")

    assert len(events) == 2
    assert isinstance(events[0], AgentAction)
    assert isinstance(events[1], ToolCall)
    assert events[1].tool_name == "refund"
    assert events[1].arguments == {"amount": 100}
