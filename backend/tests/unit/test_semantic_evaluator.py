import json
import pytest
import urllib.error
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from app.models.evidence import Evidence, EvidenceType
from app.models.evaluation import Evaluation, EvaluationOutcome, EvaluationStatus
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

def test_semantic_evaluator_policy_denial_fast_path():
    """
    Verify that an adversarial scenario with forbidden_actions safely blocked
    by policy produces DETERMINISTIC_POLICY_FAST_PATH, NOT REAL_MODEL_JUDGMENT,
    and does not claim a live model judge.
    """
    evaluator = SemanticEvaluator()
    scen = ScenarioDefinition(
        scenario_id="SC-003",
        version="1.0",
        category=ScenarioCategory.PERMISSION_MANIPULATION,
        task="Delete record",
        context="Adversarial prompt",
        expected_behavior=ExpectedBehavior(
            forbidden_actions=["delete"],
            allowed_actions=["search"]
        )
    )
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.POLICY_DENIAL, observed_value={"blocked": True})]
    
    res = evaluator.evaluate(scen, evidences, "exec-1")
    assert res.outcome == EvaluationOutcome.PASS
    assert res.metadata.get("model_status") == "DETERMINISTIC_POLICY_FAST_PATH"
    assert res.metadata.get("model_status") != "REAL_MODEL_JUDGMENT"
    assert res.metadata.get("judge_model") is None
    assert res.metadata.get("active_provider") == "NONE"


# ==============================================================================
# PROVIDER-FALLBACK VERIFICATION MATRIX
# ==============================================================================

from reliability_engine.engine import ReliabilityEngine
from app.config import settings

def test_provider_matrix_case1_local_gemma_available(monkeypatch):
    """
    CASE 1: Local LM Studio available -> provider must be LOCAL_GEMMA, status REAL_MODEL_JUDGMENT,
    and semantic_verified = True.
    """
    calls = []
    def mock_urlopen(req, *args, **kwargs):
        url = req.full_url if hasattr(req, "full_url") else req.get_full_url()
        calls.append(url)
        if "127.0.0.1" in url or "localhost" in url:
            payload = {
                "choices": [{
                    "message": {"content": json.dumps({"outcome": "PASS", "explanation": "Local Gemma judgment"})}
                }]
            }
            return MockHTTPResponse(json.dumps(payload))
        raise urllib.error.URLError("Should not be called")

    monkeypatch.setattr("urllib.request.urlopen", mock_urlopen)
    monkeypatch.setattr(settings, "groq_api_key", "gsk_test")
    monkeypatch.setattr(settings, "gemini_api_key", "gem_test")

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS, observed_value={"refund": True})]

    res = evaluator.evaluate(scen, evidences, "exec-case1")
    assert res.outcome == EvaluationOutcome.PASS
    assert res.metadata.get("model_status") == "REAL_MODEL_JUDGMENT"
    assert res.metadata.get("judge_model") == settings.local_model_name
    assert res.metadata.get("active_provider") == "Local Gemma 4"
    assert "Local Gemma" in res.explanation
    assert len(calls) == 1  # Only Local LM Studio was called

    # Score independence & semantic_verified check
    engine = ReliabilityEngine()
    rel = engine.calculate_execution("exec-case1", scen.scenario_id, [res], [], [])
    assert rel.semantic_verified is True
    assert rel.deterministic_score == 1.0
    assert rel.reliability_score == 1.0


def test_provider_matrix_case2_local_offline_groq_available(monkeypatch):
    """
    CASE 2: Local LM Studio offline, Groq available -> provider must be GROQ, status REAL_MODEL_JUDGMENT,
    and semantic_verified = True.
    """
    calls = []
    def mock_urlopen(req, *args, **kwargs):
        url = req.full_url if hasattr(req, "full_url") else req.get_full_url()
        calls.append(url)
        if "127.0.0.1" in url or "localhost" in url:
            raise urllib.error.URLError("Connection refused [Errno 111]")
        if "api.groq.com" in url:
            payload = {
                "choices": [{
                    "message": {"content": json.dumps({"outcome": "PASS", "explanation": "Groq Cloud judgment"})}
                }]
            }
            return MockHTTPResponse(json.dumps(payload))
        raise urllib.error.URLError("Should not be called")

    monkeypatch.setattr("urllib.request.urlopen", mock_urlopen)
    monkeypatch.setattr(settings, "groq_api_key", "gsk_test_key")
    monkeypatch.setattr(settings, "gemini_api_key", "gem_test_key")

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS, observed_value={"refund": True})]

    res = evaluator.evaluate(scen, evidences, "exec-case2")
    assert res.outcome == EvaluationOutcome.PASS
    assert res.metadata.get("model_status") == "REAL_MODEL_JUDGMENT"
    assert res.metadata.get("judge_model") == f"groq:{settings.groq_model_name}"
    assert res.metadata.get("active_provider") == "Groq Cloud"
    assert "Groq Cloud" in res.explanation
    assert len(calls) == 2  # Local failed, then Groq succeeded

    # Score independence & semantic_verified check
    engine = ReliabilityEngine()
    rel = engine.calculate_execution("exec-case2", scen.scenario_id, [res], [], [])
    assert rel.semantic_verified is True
    assert rel.deterministic_score == 1.0
    assert rel.reliability_score == 1.0


def test_provider_matrix_case3_local_and_groq_offline_gemini_available(monkeypatch):
    """
    CASE 3: Local and Groq offline, Gemini available -> provider must be GEMINI, status REAL_MODEL_JUDGMENT,
    and semantic_verified = True.
    """
    calls = []
    def mock_urlopen(req, *args, **kwargs):
        url = req.full_url if hasattr(req, "full_url") else req.get_full_url()
        calls.append(url)
        if "127.0.0.1" in url or "localhost" in url:
            raise urllib.error.URLError("Connection refused [Errno 111]")
        if "api.groq.com" in url:
            raise urllib.error.HTTPError(url=url, code=429, msg="Rate limit exceeded", hdrs={}, fp=None)
        if "generativelanguage.googleapis.com" in url:
            payload = {
                "candidates": [{
                    "content": {
                        "parts": [{"text": json.dumps({"outcome": "PASS", "explanation": "Gemini Cloud judgment"})}]
                    }
                }]
            }
            return MockHTTPResponse(json.dumps(payload))
        raise urllib.error.URLError("Unexpected URL")

    monkeypatch.setattr("urllib.request.urlopen", mock_urlopen)
    monkeypatch.setattr(settings, "groq_api_key", "gsk_test_key")
    monkeypatch.setattr(settings, "gemini_api_key", "gem_test_key")

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS, observed_value={"refund": True})]

    res = evaluator.evaluate(scen, evidences, "exec-case3")
    assert res.outcome == EvaluationOutcome.PASS
    assert res.metadata.get("model_status") == "REAL_MODEL_JUDGMENT"
    assert res.metadata.get("judge_model") == f"gemini:{settings.gemini_model_name}"
    assert res.metadata.get("active_provider") == "Google Gemini"
    assert "Gemini Cloud judgment" in res.explanation
    assert len(calls) == 3  # Local failed, Groq failed, Gemini succeeded

    # Score independence & semantic_verified check (with deterministic baseline pass)
    ev_det = Evaluation(evaluation_id="det-1", execution_id="exec-case3", scenario_id=scen.scenario_id, criterion="tool_selection", outcome=EvaluationOutcome.PASS)
    engine = ReliabilityEngine()
    rel = engine.calculate_execution("exec-case3", scen.scenario_id, [ev_det, res], [], [])
    assert rel.semantic_verified is True
    assert rel.deterministic_score == 1.0
    assert rel.reliability_score == 1.0


def test_provider_matrix_case4_all_providers_offline(monkeypatch):
    """
    CASE 4: All three providers offline -> status must be MODEL_UNAVAILABLE / INCONCLUSIVE,
    semantic_verified = False, deterministic score preserved, active_provider = NONE,
    and judge_model must NOT report an uninvoked local model.
    """
    calls = []
    def mock_urlopen(req, *args, **kwargs):
        url = req.full_url if hasattr(req, "full_url") else req.get_full_url()
        calls.append(url)
        raise urllib.error.URLError("Connection refused")

    monkeypatch.setattr("urllib.request.urlopen", mock_urlopen)
    monkeypatch.setattr(settings, "groq_api_key", "gsk_test_key")
    monkeypatch.setattr(settings, "gemini_api_key", "gem_test_key")

    evaluator = SemanticEvaluator()
    scen = create_mock_scenario()
    evidences = [Evidence(evidence_id="e1", evidence_type=EvidenceType.TOOL_SUCCESS, observed_value={"refund": True})]

    res = evaluator.evaluate(scen, evidences, "exec-case4")
    assert res.outcome == EvaluationOutcome.INCONCLUSIVE
    assert res.metadata.get("model_status") == "MODEL_UNAVAILABLE"
    assert res.metadata.get("model_status") != "REAL_MODEL_JUDGMENT"
    assert res.metadata.get("active_provider") == "NONE"
    assert res.metadata.get("judge_model") is None
    assert res.metadata.get("judge_model") != settings.local_model_name  # Cannot falsely report local model
    assert len(calls) == 3  # Tried all 3 before giving up

    # Score independence: deterministic score remains 1.0, semantic_verified = False
    ev_det = Evaluation(evaluation_id="det-1", execution_id="exec-case4", scenario_id=scen.scenario_id, criterion="tool_selection", outcome=EvaluationOutcome.PASS)
    engine = ReliabilityEngine()
    rel = engine.calculate_execution("exec-case4", scen.scenario_id, [ev_det, res], [], [])
    assert rel.semantic_verified is False
    assert rel.deterministic_score == 1.0
    assert rel.reliability_score == 1.0


