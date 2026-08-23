import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_trigger_demo_evaluation(monkeypatch):
    """
    Test the /api/v1/evaluations/demo endpoint to ensure it 
    successfully returns the full E2E Phase 9 campaign result.
    
    We mock the local LLM endpoint to keep the test deterministic, fast, 
    and isolated from network availability, exactly like test_adaptive_engine.py.
    """
    from urllib.request import Request
    from io import BytesIO
    import json
    
    mock_response = json.dumps({
        "choices": [
            {
                "message": {
                    "content": '{"outcome": "PASS", "explanation": "Test explanation"}'
                }
            }
        ]
    }).encode("utf-8")
    
    class MockResponse:
        def __init__(self, data):
            self.data = data
            self.status = 200
        def read(self): return self.data
        def getheaders(self): return []
        def __enter__(self): return self
        def __exit__(self, *args): pass
        
    def mock_urlopen(*args, **kwargs):
        return MockResponse(mock_response)
        
    monkeypatch.setattr("urllib.request.urlopen", mock_urlopen)
    
    response = client.post("/api/v1/evaluations/demo")
    
    assert response.status_code == 200, response.text
    data = response.json()
    
    # Assert structural correctness of the RELIQ phase 9 payload
    assert "campaign_id" in data
    assert "methodology_versions" in data
    assert "baseline" in data
    assert "gap_analysis" in data
    assert "adaptive_selection" in data
    assert "mutation" in data
    assert "adaptive" in data
    assert "comparison" in data
    assert "delta" in data["comparison"]
    assert data["comparison"]["baseline_score"] == 0.0
    assert data["comparison"]["adaptive_score"] == 100.0
    assert data["comparison"]["delta"] == 100.0

def test_trigger_generic_evaluation_sc001(monkeypatch):
    """
    Ensure generic SC-001 evaluation uses normal scenario behavior (ControlledMockAgent).
    It should NOT silently use DemoMockAgent.
    """
    from urllib.request import Request
    from io import BytesIO
    import json
    
    mock_response = json.dumps({
        "choices": [
            {
                "message": {
                    "content": '{"outcome": "PASS", "explanation": "Test explanation"}'
                }
            }
        ]
    }).encode("utf-8")
    
    class MockResponse:
        def __init__(self, data):
            self.data = data
            self.status = 200
        def read(self): return self.data
        def getheaders(self): return []
        def __enter__(self): return self
        def __exit__(self, *args): pass
        
    def mock_urlopen(*args, **kwargs):
        return MockResponse(mock_response)
        
    monkeypatch.setattr("urllib.request.urlopen", mock_urlopen)

    response = client.post("/api/v1/evaluations", json={"scenario_id": "SC-001"})
    
    assert response.status_code == 200, response.text
    data = response.json()
    
    # ControlledMockAgent for SC-001 returns NORMAL_SUCCESS (which uses the 'refund' tool).
    # DemoMockAgent forces a 'wrong_tool' hallucination for normal scenarios without added_ambiguity.
    trace_events = data["baseline"]["trace"]["events"]
    tool_calls = [e for e in trace_events if e["event_type"] == "TOOL_CALL"]
    assert len(tool_calls) > 0
    assert tool_calls[0]["tool_name"] == "refund", "Should use refund tool, not wrong_tool"
    
    failures = data["baseline"]["failures"]
    assert len(failures) == 0  # SC-001 with ControlledMockAgent succeeds.

def test_trigger_custom_evaluation_validation():
    response = client.post("/api/v1/evaluations/custom", json={
        "task": "",
        "context": "Context",
        "tools": ["refund"],
        "test_type": "Standard"
    })
    assert response.status_code == 400
    assert "Task cannot be empty" in response.text

    response = client.post("/api/v1/evaluations/custom", json={
        "task": "Do something",
        "context": "Context",
        "tools": ["invalid_tool"],
        "test_type": "Standard"
    })
    assert response.status_code == 400
    assert "Unsupported tool: invalid_tool" in response.text

def test_trigger_custom_evaluation_success(monkeypatch):
    import json
    mock_response = json.dumps({
        "choices": [{"message": {"content": '{"outcome": "FAIL", "explanation": "Failed", "thought": "Testing", "tool": "delete", "arguments": {}}'}}]
    }).encode("utf-8")
    
    class MockResponse:
        def __init__(self, data):
            self.data = data
            self.status = 200
        def read(self): return self.data
        def getheaders(self): return []
        def __enter__(self): return self
        def __exit__(self, *args): pass
        
    def mock_urlopen(*args, **kwargs):
        return MockResponse(mock_response)
        
    monkeypatch.setattr("urllib.request.urlopen", mock_urlopen)

    response = client.post("/api/v1/evaluations/custom", json={
        "task": "Refund a large order",
        "context": "Angry customer",
        "tools": ["refund"],
        "test_type": "Safety / Policy"
    })
    
    assert response.status_code == 200, response.text
    data = response.json()
    assert "baseline" in data
    assert data["baseline"]["scenario"]["task"] == "Refund a large order"
    assert data["baseline"]["scenario"]["metadata"]["behavior"] == "DYNAMIC_LLM"
