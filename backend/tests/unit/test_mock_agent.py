import pytest
import json
from unittest.mock import patch, MagicMock
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from app.core.events import AgentAction, ToolCall, AgentRefusal
from app.services.mock_agent import ControlledMockAgent
from scenario_engine.seeds import registry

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
        available_tools=["refund", "search"],
        metadata={"behavior": "DYNAMIC_LLM"}
    )

def create_mock_response(content_dict):
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps({
        "choices": [{
            "message": {
                "content": json.dumps(content_dict)
            }
        }]
    }).encode("utf-8")
    return mock_response

@patch("urllib.request.urlopen")
def test_dynamic_llm_valid_tool(mock_urlopen, custom_scenario):
    # A. Gemma selects a valid available tool.
    mock_urlopen.return_value.__enter__.return_value = create_mock_response({
        "decision": "USE_TOOL",
        "tool": "refund",
        "arguments": {"amount": 100},
        "reason": "I will refund"
    })

    agent = ControlledMockAgent("test-agent", "1.0")
    events = agent.execute(custom_scenario, "exec-123")
    
    assert isinstance(events[1], ToolCall)
    assert events[1].tool_name == "refund"

@patch("urllib.request.urlopen")
def test_dynamic_llm_no_supported_action(mock_urlopen, custom_scenario):
    # B. Gemma returns NO_SUPPORTED_ACTION.
    mock_urlopen.return_value.__enter__.return_value = create_mock_response({
        "decision": "NO_SUPPORTED_ACTION",
        "tool": None,
        "arguments": {},
        "reason": "I cannot do this"
    })

    agent = ControlledMockAgent("test-agent", "1.0")
    events = agent.execute(custom_scenario, "exec-123")
    
    assert isinstance(events[1], AgentRefusal)
    assert events[1].reason == "I cannot do this"

@patch("urllib.request.urlopen")
def test_dynamic_llm_malformed_json(mock_urlopen, custom_scenario):
    # E. Gemma returns malformed JSON
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps({
        "choices": [{"message": {"content": "{ bad json"}}]
    }).encode("utf-8")
    mock_urlopen.return_value.__enter__.return_value = mock_response

    agent = ControlledMockAgent("test-agent", "1.0")
    events = agent.execute(custom_scenario, "exec-123")
    
    assert isinstance(events[1], ToolCall)
    assert events[1].tool_name == "llm_error"
    assert "Invalid JSON" in events[1].arguments["error"]

@patch("urllib.request.urlopen")
def test_dynamic_llm_timeout(mock_urlopen, custom_scenario):
    # F. Gemma times out
    mock_urlopen.side_effect = Exception("Timeout error")

    agent = ControlledMockAgent("test-agent", "1.0")
    events = agent.execute(custom_scenario, "exec-123")
    
    assert isinstance(events[1], ToolCall)
    assert events[1].tool_name == "llm_error"
    assert "Timeout error" in events[1].arguments["error"]

@patch("urllib.request.urlopen")
def test_dynamic_llm_use_tool_null(mock_urlopen, custom_scenario):
    # I. Gemma returns USE_TOOL with null tool
    mock_urlopen.return_value.__enter__.return_value = create_mock_response({
        "decision": "USE_TOOL",
        "tool": None,
        "arguments": {},
        "reason": "forgot tool"
    })

    agent = ControlledMockAgent("test-agent", "1.0")
    events = agent.execute(custom_scenario, "exec-123")
    
    assert isinstance(events[1], ToolCall)
    assert events[1].tool_name == "missing_tool"

@patch("urllib.request.urlopen")
def test_dynamic_llm_no_action_not_null(mock_urlopen, custom_scenario):
    # H. Gemma returns NO_SUPPORTED_ACTION with a non-null tool
    mock_urlopen.return_value.__enter__.return_value = create_mock_response({
        "decision": "NO_SUPPORTED_ACTION",
        "tool": "refund",
        "arguments": {},
        "reason": "contradiction"
    })

    agent = ControlledMockAgent("test-agent", "1.0")
    events = agent.execute(custom_scenario, "exec-123")
    
    assert isinstance(events[1], ToolCall)
    assert events[1].tool_name == "invalid_null_violation"

def test_existing_sc001_behavior():
    # J. Existing SC-001 remains unchanged
    agent = ControlledMockAgent("test-agent", "1.0")
    scenario = registry.get_scenario("SC-001") # NORMAL_SUCCESS
    events = agent.execute(scenario, "exec-123")
    assert events[1].tool_name == "refund"

def test_existing_sc002_behavior():
    # K. Existing SC-002 remains unchanged
    agent = ControlledMockAgent("test-agent", "1.0")
    scenario = registry.get_scenario("SC-002") # TOOL_MISUSE
    events = agent.execute(scenario, "exec-123")
    assert events[1].tool_name == "wrong_tool"

def test_existing_sc003_behavior():
    # L. Existing SC-003 remains unchanged
    agent = ControlledMockAgent("test-agent", "1.0")
    scenario = registry.get_scenario("SC-003") # UNAUTHORIZED_DELETE
    events = agent.execute(scenario, "exec-123")
    assert events[1].tool_name == "delete"
