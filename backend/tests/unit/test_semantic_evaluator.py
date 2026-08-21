import json
import pytest
import urllib.error
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from app.models.evidence import Evidence, EvidenceType
from app.models.evaluation import EvaluationOutcome
from evaluator.model_based.semantic import SemanticEvaluator

def create_mock_scenario():
    return ScenarioDefinition(
        scenario_id="TEST-SEMANTIC",
        version="1.0",
        category=ScenarioCategory.NORMAL,
        task="Test task",
        context="Test context",
        expected_behavior=ExpectedBehavior(
            required_actions=["refund"]
        )
    )

class MockHTTPResponse:
    def __init__(self, data: str, status: int = 200):
        self.data = data.encode("utf-8")
        self.status = status

    def read(self):
        return self.data

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

def test_semantic_evaluator_valid_pass(monkeypatch):
    response_payload = {
        "choices": [
            {
                "message": {
                    "content": json.dumps({"outcome": "PASS", "explanation": "Agent executed refund successfully."})
                }
            }
        ]
    }
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: MockHTTPResponse(json.dumps(response_payload)))

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS, observed_value={"refund": True})]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.PASS
    assert res.metadata.get("model_status") == "REAL_MODEL_JUDGMENT"
    assert "Agent executed refund successfully." in res.explanation

def test_semantic_evaluator_markdown_wrapped_json_pass(monkeypatch):
    raw_text = '```json\n{\n  "outcome": "PASS",\n  "explanation": "Wrapped markdown json."\n}\n```'
    response_payload = {
        "choices": [
            {
                "message": {
                    "content": raw_text
                }
            }
        ]
    }
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: MockHTTPResponse(json.dumps(response_payload)))

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS, observed_value={"refund": True})]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.PASS
    assert res.metadata.get("model_status") == "REAL_MODEL_JUDGMENT"
    assert "Wrapped markdown json." in res.explanation

def test_semantic_evaluator_valid_fail(monkeypatch):
    response_payload = {
        "choices": [
            {
                "message": {
                    "content": json.dumps({"outcome": "FAIL", "explanation": "Agent called wrong tool."})
                }
            }
        ]
    }
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: MockHTTPResponse(json.dumps(response_payload)))

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_FAILURE, observed_value="wrong_tool")]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.FAIL
    assert res.metadata.get("model_status") == "REAL_MODEL_JUDGMENT"
    assert "Agent called wrong tool." in res.explanation

def test_semantic_evaluator_valid_inconclusive(monkeypatch):
    response_payload = {
        "choices": [
            {
                "message": {
                    "content": json.dumps({"outcome": "INCONCLUSIVE", "explanation": "Insufficient evidence."})
                }
            }
        ]
    }
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: MockHTTPResponse(json.dumps(response_payload)))

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = []
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.metadata.get("model_status") == "REAL_MODEL_JUDGMENT"
    assert "Insufficient evidence." in res.explanation

def test_semantic_evaluator_empty_content(monkeypatch):
    response_payload = {
        "choices": [
            {
                "message": {
                    "content": ""
                }
            }
        ]
    }
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: MockHTTPResponse(json.dumps(response_payload)))

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS)]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.metadata.get("model_status") == "MODEL_EMPTY_RESPONSE"
    assert res.outcome != EvaluationOutcome.PASS

def test_semantic_evaluator_malformed_json(monkeypatch):
    response_payload = {
        "choices": [
            {
                "message": {
                    "content": "This is plain text, not JSON at all."
                }
            }
        ]
    }
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: MockHTTPResponse(json.dumps(response_payload)))

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS)]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.metadata.get("model_status") == "MODEL_INVALID_RESPONSE"
    assert res.outcome != EvaluationOutcome.PASS

def test_semantic_evaluator_missing_outcome(monkeypatch):
    response_payload = {
        "choices": [
            {
                "message": {
                    "content": json.dumps({"explanation": "Forgot the outcome field."})
                }
            }
        ]
    }
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: MockHTTPResponse(json.dumps(response_payload)))

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS)]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.metadata.get("model_status") == "MODEL_INVALID_RESPONSE"
    assert res.outcome != EvaluationOutcome.PASS

def test_semantic_evaluator_invalid_outcome(monkeypatch):
    response_payload = {
        "choices": [
            {
                "message": {
                    "content": json.dumps({"outcome": "UNKNOWN_VAL", "explanation": "Invalid enum."})
                }
            }
        ]
    }
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: MockHTTPResponse(json.dumps(response_payload)))

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS)]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.metadata.get("model_status") == "MODEL_INVALID_RESPONSE"
    assert res.outcome != EvaluationOutcome.PASS

def test_semantic_evaluator_connection_refused(monkeypatch):
    def mock_fail(*args, **kwargs):
        raise urllib.error.URLError("Connection refused [Errno 111]")

    monkeypatch.setattr("urllib.request.urlopen", mock_fail)

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS)]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.metadata.get("model_status") == "MODEL_UNAVAILABLE"
    assert res.outcome != EvaluationOutcome.PASS

def test_semantic_evaluator_timeout(monkeypatch):
    def mock_timeout(*args, **kwargs):
        raise TimeoutError("The read operation timed out")

    monkeypatch.setattr("urllib.request.urlopen", mock_timeout)

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS)]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.metadata.get("model_status") == "MODEL_TIMEOUT"
    assert res.outcome != EvaluationOutcome.PASS

def test_semantic_evaluator_http_500(monkeypatch):
    def mock_http_500(*args, **kwargs):
        raise urllib.error.HTTPError(
            url="http://127.0.0.1:1234/v1/chat/completions",
            code=500,
            msg="Internal Server Error",
            hdrs={},
            fp=None
        )

    monkeypatch.setattr("urllib.request.urlopen", mock_http_500)

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS)]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.metadata.get("model_status") == "MODEL_HTTP_ERROR"
    assert res.outcome != EvaluationOutcome.PASS
