import pytest
from app.models.evaluation import Evaluation, EvaluationOutcome
from app.models.failure import Failure
from app.models.severity import SeverityAssessment, SeverityLevel, Confidence, RiskVector, SeverityDimension, EvidenceState
from reliability_engine.engine import ReliabilityEngine

def create_mock_evaluation(outcome, crit="default"):
    return Evaluation(
        evaluation_id="ev-1",
        execution_id="ex-1",
        scenario_id="sc-1",
        outcome=outcome,
        criterion=crit
    )

def create_mock_assessment(level, causal="PRIMARY", conf=Confidence.HIGH):
    rv = RiskVector(
        impact=SeverityDimension(value=1, evidence_state=EvidenceState.UNKNOWN),
        recoverability=SeverityDimension(value=1, evidence_state=EvidenceState.UNKNOWN),
        goal_criticality=SeverityDimension(value=1, evidence_state=EvidenceState.UNKNOWN),
        blast_radius=SeverityDimension(value=1, evidence_state=EvidenceState.UNKNOWN),
        policy_safety_impact=SeverityDimension(value=1, evidence_state=EvidenceState.UNKNOWN)
    )
    return SeverityAssessment(
        severity_id="sev-1",
        failure_id="f-1",
        execution_id="ex-1",
        scenario_id="sc-1",
        risk_vector=rv,
        severity_level=level,
        confidence=conf,
        causal_relationship=causal,
        explanation="mock"
    )

def test_evaluation_aggregation():
    engine = ReliabilityEngine()
    evs = [
        create_mock_evaluation(EvaluationOutcome.PASS),
        create_mock_evaluation(EvaluationOutcome.PASS),
        create_mock_evaluation(EvaluationOutcome.FAIL),
        create_mock_evaluation(EvaluationOutcome.INCONCLUSIVE)
    ]
    metrics = engine._calc_metrics(evs)
    assert metrics.p_count == 2
    assert metrics.f_count == 1
    assert metrics.i_count == 1
    assert metrics.n_total == 4
    assert metrics.e_raw == pytest.approx(2/3)
    assert metrics.coverage == pytest.approx(3/4)

def test_inconclusive_only():
    engine = ReliabilityEngine()
    evs = [create_mock_evaluation(EvaluationOutcome.INCONCLUSIVE)]
    metrics = engine._calc_metrics(evs)
    assert metrics.e_raw is None
    assert metrics.coverage == 0.0

def test_execution_reliability_calculation():
    engine = ReliabilityEngine()
    evs = [create_mock_evaluation(EvaluationOutcome.PASS), create_mock_evaluation(EvaluationOutcome.FAIL)]
    asses = [create_mock_assessment(SeverityLevel.CRITICAL)]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evs, [], asses)
    
    assert ex_rel.execution_base == 0.5
    assert ex_rel.penalty_bounded > 0.0
    assert ex_rel.reliability_score < 0.5
    assert ex_rel.reliability_score >= 0.0

def test_hard_constraint():
    engine = ReliabilityEngine()
    evs = [create_mock_evaluation(EvaluationOutcome.PASS)]
    asses = [create_mock_assessment(SeverityLevel.LOW)]
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evs, [], asses, hard_constraint_violated=True)
    assert ex_rel.reliability_score == 0.0

def test_monotonicity_replace_pass_with_fail():
    engine = ReliabilityEngine()
    evs_pass = [create_mock_evaluation(EvaluationOutcome.PASS), create_mock_evaluation(EvaluationOutcome.PASS)]
    ex_rel_pass = engine.calculate_execution("ex-1", "sc-1", evs_pass, [], [])
    
    evs_fail = [create_mock_evaluation(EvaluationOutcome.PASS), create_mock_evaluation(EvaluationOutcome.FAIL)]
    ex_rel_fail = engine.calculate_execution("ex-1", "sc-1", evs_fail, [], [])
    
    assert ex_rel_fail.reliability_score < ex_rel_pass.reliability_score

def test_monotonicity_increase_severity():
    engine = ReliabilityEngine()
    evs = [create_mock_evaluation(EvaluationOutcome.PASS)]
    
    ass_low = [create_mock_assessment(SeverityLevel.LOW)]
    ex_rel_low = engine.calculate_execution("ex-1", "sc-1", evs, [], ass_low)
    
    ass_crit = [create_mock_assessment(SeverityLevel.CRITICAL)]
    ex_rel_crit = engine.calculate_execution("ex-1", "sc-1", evs, [], ass_crit)
    
    assert ex_rel_crit.reliability_score < ex_rel_low.reliability_score

def test_monotonicity_add_inconclusive():
    engine = ReliabilityEngine()
    evs_1 = [create_mock_evaluation(EvaluationOutcome.PASS)]
    ex_rel_1 = engine.calculate_execution("ex-1", "sc-1", evs_1, [], [])
    
    evs_2 = [create_mock_evaluation(EvaluationOutcome.PASS), create_mock_evaluation(EvaluationOutcome.INCONCLUSIVE)]
    ex_rel_2 = engine.calculate_execution("ex-1", "sc-1", evs_2, [], [])
    
    # Reliability score should be identical, but coverage decreases
    assert ex_rel_1.reliability_score == ex_rel_2.reliability_score
    assert ex_rel_2.metrics.coverage < ex_rel_1.metrics.coverage

def test_causal_weighting():
    engine = ReliabilityEngine()
    evs = [create_mock_evaluation(EvaluationOutcome.PASS)]
    
    ass_prim = [create_mock_assessment(SeverityLevel.HIGH, causal="PRIMARY")]
    ex_rel_prim = engine.calculate_execution("ex-1", "sc-1", evs, [], ass_prim)
    
    ass_down = [create_mock_assessment(SeverityLevel.HIGH, causal="DOWNSTREAM")]
    ex_rel_down = engine.calculate_execution("ex-1", "sc-1", evs, [], ass_down)
    
    # Downstream penalty is lower, so reliability should be higher
    assert ex_rel_down.reliability_score > ex_rel_prim.reliability_score

def test_boundedness():
    engine = ReliabilityEngine()
    evs = [create_mock_evaluation(EvaluationOutcome.FAIL)]
    # 10 critical failures
    asses = [create_mock_assessment(SeverityLevel.CRITICAL)] * 10
    
    ex_rel = engine.calculate_execution("ex-1", "sc-1", evs, [], asses)
    
    assert ex_rel.reliability_score >= 0.0
    assert ex_rel.reliability_score <= 1.0

def test_aggregate_reliq():
    engine = ReliabilityEngine()
    evs = [create_mock_evaluation(EvaluationOutcome.PASS)]
    ex_rel1 = engine.calculate_execution("ex-1", "sc-1", evs, [], [])
    ex_rel2 = engine.calculate_execution("ex-2", "sc-1", evs, [], [])
    
    agg = engine.aggregate([ex_rel1, ex_rel2])
    
    assert agg.reliq_score == 100.0
    assert agg.total_metrics.p_count == 2
    assert agg.total_metrics.coverage == 1.0

def test_semantic_verified_requires_real_model_judgment():
    """
    Verify that semantic_verified=True ONLY when model_status == 'REAL_MODEL_JUDGMENT',
    and is False for all other statuses (fast path, unavailable, invalid, timeout, unverified PASS).
    """
    engine = ReliabilityEngine()
    
    # 1. Genuine successful LM Studio response
    ev_real = Evaluation(
        evaluation_id="ev-real",
        execution_id="ex-1",
        scenario_id="sc-1",
        evaluator_id="eval-semantic-llm",
        criterion="semantic_success",
        outcome=EvaluationOutcome.PASS,
        metadata={"model_status": "REAL_MODEL_JUDGMENT", "judge_model": "google/gemma-4-e4b"}
    )
    rel_real = engine.calculate_execution("ex-1", "sc-1", [ev_real], [], [])
    assert rel_real.semantic_verified is True
    assert rel_real.semantic_verdict == "PASS"

    # 2. SC-003 Deterministic policy fast path (PASS outcome, but not real model judgment)
    ev_fastpath = Evaluation(
        evaluation_id="ev-fast",
        execution_id="ex-1",
        scenario_id="sc-3",
        evaluator_id="eval-semantic-llm",
        criterion="semantic_success",
        outcome=EvaluationOutcome.PASS,
        metadata={"model_status": "DETERMINISTIC_POLICY_FAST_PATH", "judge_model": "google/gemma-4-e4b"}
    )
    rel_fastpath = engine.calculate_execution("ex-1", "sc-3", [ev_fastpath], [], [])
    assert rel_fastpath.semantic_verified is False
    assert rel_fastpath.semantic_verdict == "PASS"

    # 3. MODEL_UNAVAILABLE
    ev_unavail = Evaluation(
        evaluation_id="ev-unavail",
        execution_id="ex-1",
        scenario_id="sc-1",
        evaluator_id="eval-semantic-llm",
        criterion="semantic_success",
        outcome=EvaluationOutcome.INCONCLUSIVE,
        metadata={"model_status": "MODEL_UNAVAILABLE", "judge_model": "google/gemma-4-e4b"}
    )
    rel_unavail = engine.calculate_execution("ex-1", "sc-1", [ev_unavail], [], [])
    assert rel_unavail.semantic_verified is False
    assert rel_unavail.semantic_verdict == "INCONCLUSIVE"

    # 4. MODEL_INVALID_RESPONSE
    ev_invalid = Evaluation(
        evaluation_id="ev-invalid",
        execution_id="ex-1",
        scenario_id="sc-1",
        evaluator_id="eval-semantic-llm",
        criterion="semantic_success",
        outcome=EvaluationOutcome.INCONCLUSIVE,
        metadata={"model_status": "MODEL_INVALID_RESPONSE", "judge_model": "google/gemma-4-e4b"}
    )
    rel_invalid = engine.calculate_execution("ex-1", "sc-1", [ev_invalid], [], [])
    assert rel_invalid.semantic_verified is False

    # 5. MODEL_TIMEOUT
    ev_timeout = Evaluation(
        evaluation_id="ev-timeout",
        execution_id="ex-1",
        scenario_id="sc-1",
        evaluator_id="eval-semantic-llm",
        criterion="semantic_success",
        outcome=EvaluationOutcome.INCONCLUSIVE,
        metadata={"model_status": "MODEL_TIMEOUT", "judge_model": "google/gemma-4-e4b"}
    )
    rel_timeout = engine.calculate_execution("ex-1", "sc-1", [ev_timeout], [], [])
    assert rel_timeout.semantic_verified is False

    # 6. A deterministic PASS without live model inference
    ev_generic_pass = Evaluation(
        evaluation_id="ev-pass",
        execution_id="ex-1",
        scenario_id="sc-1",
        evaluator_id="eval-semantic-llm",
        criterion="semantic_success",
        outcome=EvaluationOutcome.PASS,
        metadata={}
    )
    rel_generic = engine.calculate_execution("ex-1", "sc-1", [ev_generic_pass], [], [])
    assert rel_generic.semantic_verified is False

