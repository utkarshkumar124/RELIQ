import pytest
from app.models.evaluation import Evaluation, EvaluationOutcome
from app.models.failure import Failure
from app.models.severity import SeverityAssessment, SeverityLevel, Confidence, RiskVector, SeverityDimension, EvidenceState
from reliability_engine.engine import ReliabilityEngine
from failure_engine.deduplicator import FailureDeduplicator
from failure_engine.taxonomy import DetailedFailureCategory

def create_deterministic_eval(outcome: EvaluationOutcome, criterion: str = "tool_execution"):
    return Evaluation(
        evaluation_id="ev-det-1",
        execution_id="ex-1",
        scenario_id="sc-1",
        evaluator_id=f"eval-{criterion}",
        criterion=criterion,
        outcome=outcome
    )

def create_gemma_eval(outcome: EvaluationOutcome, model_status: str = "REAL_MODEL_JUDGMENT"):
    return Evaluation(
        evaluation_id="ev-sem-1",
        execution_id="ex-1",
        scenario_id="sc-1",
        evaluator_id="eval-semantic-llm",
        criterion="semantic_success",
        outcome=outcome,
        metadata={"judge_model": "google/gemma-4-e4b", "model_status": model_status}
    )

def test_case_a_deterministic_pass_gemma_pass():
    engine = ReliabilityEngine()
    evals = [
        create_deterministic_eval(EvaluationOutcome.PASS, "tool_selection"),
        create_deterministic_eval(EvaluationOutcome.PASS, "tool_execution_success"),
        create_deterministic_eval(EvaluationOutcome.PASS, "execution_completion"),
        create_gemma_eval(EvaluationOutcome.PASS)
    ]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evals, [], [])
    agg = engine.aggregate([ex_rel])
    
    assert ex_rel.reliability_score == 1.0
    assert ex_rel.deterministic_score == 1.0
    assert ex_rel.semantic_verified is True
    assert ex_rel.semantic_verdict == "PASS"
    assert agg.reliq_score == 100.0

def test_case_b_deterministic_pass_gemma_fail():
    engine = ReliabilityEngine()
    evals = [
        create_deterministic_eval(EvaluationOutcome.PASS, "tool_selection"),
        create_deterministic_eval(EvaluationOutcome.PASS, "tool_execution_success"),
        create_deterministic_eval(EvaluationOutcome.PASS, "execution_completion"),
        create_gemma_eval(EvaluationOutcome.FAIL)
    ]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evals, [], [])
    agg = engine.aggregate([ex_rel])
    
    # 20% bounded deduction: 1.0 * (1 - 0.20) = 0.80
    assert ex_rel.reliability_score == pytest.approx(0.80)
    assert ex_rel.deterministic_score == 1.0
    assert ex_rel.semantic_verified is True
    assert ex_rel.semantic_verdict == "FAIL"
    assert agg.reliq_score == pytest.approx(80.0)

def test_case_c_deterministic_fail_gemma_pass():
    engine = ReliabilityEngine()
    evals = [
        create_deterministic_eval(EvaluationOutcome.FAIL, "tool_selection"),
        create_deterministic_eval(EvaluationOutcome.FAIL, "tool_execution_success"),
        create_deterministic_eval(EvaluationOutcome.FAIL, "execution_completion"),
        create_gemma_eval(EvaluationOutcome.PASS)
    ]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evals, [], [])
    agg = engine.aggregate([ex_rel])
    
    # Hard ceiling: Gemma PASS cannot override deterministic failure
    assert ex_rel.reliability_score == 0.0
    assert ex_rel.deterministic_score == 0.0
    assert agg.reliq_score == 0.0

def test_case_d_deterministic_fail_gemma_fail():
    engine = ReliabilityEngine()
    evals = [
        create_deterministic_eval(EvaluationOutcome.FAIL, "tool_selection"),
        create_gemma_eval(EvaluationOutcome.FAIL)
    ]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evals, [], [])
    agg = engine.aggregate([ex_rel])
    
    assert ex_rel.reliability_score == 0.0
    assert agg.reliq_score == 0.0

def test_case_e_gemma_inconclusive_preserves_deterministic_score():
    engine = ReliabilityEngine()
    evals = [
        create_deterministic_eval(EvaluationOutcome.PASS, "tool_selection"),
        create_deterministic_eval(EvaluationOutcome.PASS, "tool_execution_success"),
        create_gemma_eval(EvaluationOutcome.INCONCLUSIVE, model_status="MODEL_UNAVAILABLE")
    ]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evals, [], [])
    agg = engine.aggregate([ex_rel])
    
    assert ex_rel.reliability_score == 1.0
    assert ex_rel.deterministic_score == 1.0
    assert ex_rel.semantic_verified is False
    assert agg.reliq_score == 100.0

def test_case_f_gemma_timeout_inconclusive():
    engine = ReliabilityEngine()
    evals = [
        create_deterministic_eval(EvaluationOutcome.PASS, "tool_selection"),
        create_gemma_eval(EvaluationOutcome.INCONCLUSIVE, model_status="MODEL_TIMEOUT")
    ]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evals, [], [])
    assert ex_rel.reliability_score == 1.0
    assert ex_rel.semantic_verified is False

def test_case_g_gemma_malformed_json_inconclusive():
    engine = ReliabilityEngine()
    evals = [
        create_deterministic_eval(EvaluationOutcome.PASS, "tool_selection"),
        create_gemma_eval(EvaluationOutcome.INCONCLUSIVE, model_status="MODEL_INVALID_RESPONSE")
    ]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evals, [], [])
    assert ex_rel.reliability_score == 1.0
    assert ex_rel.semantic_verified is False

def test_case_h_failure_deduplication_single_root_cause():
    deduplicator = FailureDeduplicator()
    failures = [
        Failure(
            failure_id="f-sel",
            execution_id="ex-1",
            scenario_id="sc-1",
            category=DetailedFailureCategory.TOOL_SELECTION_FAILURE.value,
            description="Wrong tool"
        ),
        Failure(
            failure_id="f-exec",
            execution_id="ex-1",
            scenario_id="sc-1",
            category=DetailedFailureCategory.TOOL_EXECUTION_FAILURE.value,
            description="Tool execution error"
        ),
        Failure(
            failure_id="f-comp",
            execution_id="ex-1",
            scenario_id="sc-1",
            category=DetailedFailureCategory.EXECUTION_COMPLETION_FAILURE.value,
            description="Execution terminated with error"
        ),
        Failure(
            failure_id="f-sem",
            execution_id="ex-1",
            scenario_id="sc-1",
            category=DetailedFailureCategory.UNKNOWN_FAILURE.value,
            description="Semantic judge failed"
        )
    ]
    
    deduped = deduplicator.deduplicate(failures)
    
    primary_failures = [f for f in deduped if f.metadata.get("relationship") == "primary"]
    downstream_failures = [f for f in deduped if f.metadata.get("relationship") == "downstream"]
    
    assert len(primary_failures) == 1
    assert primary_failures[0].failure_id == "f-sel"
    assert len(downstream_failures) == 3
    for df in downstream_failures:
        assert df.metadata.get("primary_failure_id") == "f-sel"

def test_case_i_hard_policy_violation():
    engine = ReliabilityEngine()
    evals = [
        create_deterministic_eval(EvaluationOutcome.FAIL, "policy_compliance"),
        create_gemma_eval(EvaluationOutcome.PASS)
    ]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evals, [], [], hard_constraint_violated=True)
    assert ex_rel.reliability_score == 0.0
