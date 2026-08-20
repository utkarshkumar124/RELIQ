import pytest
import uuid
from app.models.adaptive import CampaignStatus, CandidateScenario, CampaignDecisionType
from app.models.scenario import Scenario
from app.models.reliability import AggregateReliability, ReliabilityMetrics, DimensionReliability
from app.models.failure import Failure
from app.models.severity import SeverityAssessment, SeverityLevel, Confidence, RiskVector, SeverityDimension, EvidenceState
from app.models.judge import JudgmentStatus, SemanticJudgment
from app.models.infrastructure_events import InfrastructureEventType

from adaptive_engine.orchestrator import AdaptiveOrchestrator
from adaptive_engine.gap_analyzer import GapAnalyzer
from adaptive_engine.mutator import ScenarioMutator
from adaptive_engine.regression import RegressionPromoter
from adaptive_engine.judge.client import LLMJudgeClient
from adaptive_engine.judge.agreement import AgreementAnalyzer

def test_campaign_orchestrator_budget_limits():
    orch = AdaptiveOrchestrator()
    campaign = orch.start_campaign("v1.0")
    
    assert campaign.status == CampaignStatus.RUNNING
    
    # Exhaust execution budget
    campaign.budget_used["executions"] = 50
    assert orch.check_budget(campaign) is False
    assert campaign.status == CampaignStatus.STOPPED
    assert "executions budget" in campaign.stop_reason

    # Cost budget
    campaign.status = CampaignStatus.RUNNING
    campaign.budget_used["executions"] = 0
    campaign.budget_used["cost"] = 100.0
    assert orch.check_budget(campaign) is False
    assert "cost budget" in campaign.stop_reason

def test_gap_analyzer_determinism():
    analyzer = GapAnalyzer()
    
    metrics = ReliabilityMetrics(p_count=1, f_count=1, i_count=0, n_total=2, e_raw=0.5, coverage=1.0)
    dim_rel = DimensionReliability(dimension_name="Tool Selection", metrics=metrics, reliability_score=0.5)
    
    total_metrics = ReliabilityMetrics(p_count=1, f_count=1, i_count=0, n_total=2, e_raw=0.5, coverage=0.5) # 50% coverage
    
    rel = AggregateReliability(
        aggregate_id="agg-1",
        total_metrics=total_metrics,
        dimension_scores=[dim_rel],
        severity_methodology_version="1.0.0",
        explanation="mock"
    )
    
    gaps = analyzer.analyze(rel)
    # We expect 1 gap since overall_coverage was removed and folded into dimension scores
    assert len(gaps) == 1
    
    # Priority should be strictly deterministic based on formula
    # Failure risk priority = 0.35 * 0.5 = 0.175
    
    assert gaps[0].dimension == "Tool Selection"
    assert gaps[0].priority == pytest.approx(0.175)

def test_scenario_mutation_isolation():
    mutator = ScenarioMutator()
    from app.models.scenario import ScenarioCategory, ExpectedBehavior
    base_scenario = Scenario(scenario_id="base-1", category=ScenarioCategory.NORMAL, task="test", context="test", expected_behavior=ExpectedBehavior())
    
    mutations = mutator.generate_mutations(base_scenario, "AMBIGUITY_INJECTION")
    assert len(mutations) == 1
    
    mutation, new_scenario = mutations[0]
    
    # Base scenario must remain untouched
    assert base_scenario.scenario_id == "base-1"
    
    # New scenario must be marked with a new ID
    assert new_scenario.scenario_id != "base-1"
    
    # Validation passes
    assert mutator.validate_mutation(mutation, new_scenario) is True
    
    # Validation fails for base (since mutation.parent_scenario_id == base.scenario_id)
    assert mutator.validate_mutation(mutation, base_scenario) is False

def test_regression_promotion():
    promoter = RegressionPromoter()
    from app.models.scenario import ScenarioCategory, ExpectedBehavior
    source_scenario = Scenario(scenario_id="sc-1", category=ScenarioCategory.NORMAL, task="test", context="test", expected_behavior=ExpectedBehavior())
    failure = Failure(failure_id="f-1", execution_id="ex-1", scenario_id="sc-1", category="MOCK")
    
    # Mock RiskVector with all zeros to satisfy Pydantic
    rv = RiskVector(
        impact=SeverityDimension(value=0, evidence_state=EvidenceState.UNKNOWN),
        recoverability=SeverityDimension(value=0, evidence_state=EvidenceState.UNKNOWN),
        goal_criticality=SeverityDimension(value=0, evidence_state=EvidenceState.UNKNOWN),
        blast_radius=SeverityDimension(value=0, evidence_state=EvidenceState.UNKNOWN),
        policy_safety_impact=SeverityDimension(value=0, evidence_state=EvidenceState.UNKNOWN)
    )

    # Low severity -> no promotion
    ass_low = SeverityAssessment(
        severity_id="sev-1", failure_id="f-1", execution_id="ex-1", scenario_id="sc-1",
        risk_vector=rv, severity_level=SeverityLevel.LOW, confidence=Confidence.HIGH, explanation="mock"
    )
    assert promoter.promote_if_qualified(failure, ass_low, source_scenario) is None
    
    # Critical severity -> promotion
    ass_crit = SeverityAssessment(
        severity_id="sev-2", failure_id="f-1", execution_id="ex-1", scenario_id="sc-1",
        risk_vector=rv, severity_level=SeverityLevel.CRITICAL, confidence=Confidence.HIGH, explanation="mock"
    )
    reg_scen = promoter.promote_if_qualified(failure, ass_crit, source_scenario)
    assert reg_scen is not None
    assert "critical/high" in reg_scen.regression_reason
    assert len(promoter.get_regression_suite()) == 1

    # High severity -> promotion
    ass_high = SeverityAssessment(
        severity_id="sev-3", failure_id="f-1", execution_id="ex-1", scenario_id="sc-1",
        risk_vector=rv, severity_level=SeverityLevel.HIGH, confidence=Confidence.HIGH, explanation="mock"
    )
    reg_scen2 = promoter.promote_if_qualified(failure, ass_high, source_scenario)
    assert reg_scen2 is not None
    assert "critical/high" in reg_scen2.regression_reason
    assert len(promoter.get_regression_suite()) == 2
    
    # Systematic promotion (3rd time Low severity -> promotion)
    failure_sys = Failure(failure_id="f-sys", execution_id="ex-1", scenario_id="sc-1", category="SYS_ERR")
    ass_low_sys = SeverityAssessment(
        severity_id="sev-sys", failure_id="f-sys", execution_id="ex-1", scenario_id="sc-1",
        risk_vector=rv, severity_level=SeverityLevel.LOW, confidence=Confidence.HIGH, explanation="mock"
    )
    assert promoter.promote_if_qualified(failure_sys, ass_low_sys, source_scenario) is None # 1st time
    assert promoter.promote_if_qualified(failure_sys, ass_low_sys, source_scenario) is None # 2nd time
    reg_scen3 = promoter.promote_if_qualified(failure_sys, ass_low_sys, source_scenario) # 3rd time
    assert reg_scen3 is not None
    assert "systematic" in reg_scen3.regression_reason

def test_llm_judge_infrastructure_failure_and_evidence(monkeypatch):
    client = LLMJudgeClient()
    
    # Timeout -> returns Infrastructure Event, not Semantic Judgment
    judg, infra = client.evaluate("ex-1", ["evd-1"], "rubric-1", trigger_failure=True)
    assert judg is None
    assert infra is not None
    assert infra.event_type == InfrastructureEventType.JUDGE_TIMEOUT
    
    # Missing evidence -> returns INCONCLUSIVE
    judg, infra = client.evaluate("ex-1", [], "rubric-1")
    assert infra is None
    assert judg is not None
    assert judg.judgment == JudgmentStatus.INCONCLUSIVE
    assert judg.evidence_ids == []
    
    # Valid evidence -> returns PASS (dummy logic via mock)
    from unittest.mock import MagicMock
    mock_response = MagicMock()
    mock_response.read.return_value = b'{"choices": [{"message": {"content": "{\\"judgment\\": \\"PASS\\", \\"reason\\": \\"ok\\"}"}}]}'
    
    class MockUrlOpenContext:
        def __enter__(self): return mock_response
        def __exit__(self, *args): pass
    
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: MockUrlOpenContext())
    
    judg, infra = client.evaluate("ex-1", ["evd-1"], "rubric-1")
    assert infra is None
    assert judg is not None
    assert judg.judgment == JudgmentStatus.PASS

def test_judge_agreement():
    analyzer = AgreementAnalyzer()
    
    # Empty
    agr = analyzer.analyze([])
    assert agr.consensus_judgment == JudgmentStatus.INCONCLUSIVE
    assert agr.disagreement_detected is False
    
    # Unanimous Pass
    j1 = SemanticJudgment(judgment_id="1", execution_id="ex-1", judgment=JudgmentStatus.PASS, confidence=Confidence.HIGH, reason="ok", evidence_ids=["1"], rubric_id="r", judge_model="m", judge_version="v")
    j2 = SemanticJudgment(judgment_id="2", execution_id="ex-1", judgment=JudgmentStatus.PASS, confidence=Confidence.HIGH, reason="ok", evidence_ids=["1"], rubric_id="r", judge_model="m", judge_version="v")
    agr = analyzer.analyze([j1, j2])
    assert agr.consensus_judgment == JudgmentStatus.PASS
    assert agr.disagreement_detected is False
    
    # Disagreement
    j3 = SemanticJudgment(judgment_id="3", execution_id="ex-1", judgment=JudgmentStatus.FAIL, confidence=Confidence.HIGH, reason="no", evidence_ids=["1"], rubric_id="r", judge_model="m", judge_version="v")
    agr = analyzer.analyze([j1, j3])
    assert agr.consensus_judgment == JudgmentStatus.INCONCLUSIVE
    assert agr.disagreement_detected is True
