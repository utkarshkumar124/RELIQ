import pytest
from app.models.failure import Failure
from app.models.severity import (
    SeverityLevel, EvidenceState, Confidence, SeverityDimension, RiskVector, SeverityAssessment
)
from severity_engine.classifier import SeverityClassifier
from severity_engine.engine import SeverityEngine

def test_dimension_bounds():
    with pytest.raises(ValueError):
        SeverityDimension(value=5, evidence_state=EvidenceState.UNKNOWN)
    with pytest.raises(ValueError):
        SeverityDimension(value=-1, evidence_state=EvidenceState.UNKNOWN)
    
    dim = SeverityDimension(value=4, evidence_state=EvidenceState.UNKNOWN)
    assert dim.value == 4

def test_deterministic_classifier():
    classifier = SeverityClassifier()
    # Max is 4 -> CRITICAL
    rv = RiskVector(
        impact=SeverityDimension(value=1, evidence_state=EvidenceState.UNKNOWN),
        recoverability=SeverityDimension(value=1, evidence_state=EvidenceState.UNKNOWN),
        goal_criticality=SeverityDimension(value=1, evidence_state=EvidenceState.UNKNOWN),
        blast_radius=SeverityDimension(value=4, evidence_state=EvidenceState.UNKNOWN),
        policy_safety_impact=SeverityDimension(value=1, evidence_state=EvidenceState.UNKNOWN)
    )
    assert classifier.classify(rv) == SeverityLevel.CRITICAL
    
    # Max is 2 -> MEDIUM
    rv.blast_radius.value = 2
    assert classifier.classify(rv) == SeverityLevel.MEDIUM
    
    # Max is 0 -> LOW
    rv.blast_radius.value = 0
    rv.impact.value = 0
    rv.recoverability.value = 0
    rv.goal_criticality.value = 0
    rv.policy_safety_impact.value = 0
    assert classifier.classify(rv) == SeverityLevel.LOW

def test_engine_sc001_no_failures():
    engine = SeverityEngine()
    assessments = engine.assess([])
    assert len(assessments) == 0

def test_engine_sc002_causality():
    f1 = Failure(
        failure_id="f-1", execution_id="ex-1", scenario_id="sc-2",
        category="TOOL_SELECTION_FAILURE", metadata={"relationship": "PRIMARY"}
    )
    f2 = Failure(
        failure_id="f-2", execution_id="ex-1", scenario_id="sc-2",
        category="TOOL_EXECUTION_FAILURE", metadata={"relationship": "DOWNSTREAM", "primary_failure_id": "f-1"}
    )
    engine = SeverityEngine()
    assessments = engine.assess([f1, f2])
    
    assert len(assessments) == 2
    assert assessments[0].causal_relationship == "PRIMARY"
    assert assessments[1].causal_relationship == "DOWNSTREAM"
    assert assessments[1].primary_failure_id == "f-1"

def test_missing_dimension_unknown():
    f = Failure(
        failure_id="f-1", execution_id="ex-1", scenario_id="sc-1",
        category="UNKNOWN_FAILURE"
    )
    engine = SeverityEngine()
    assessments = engine.assess([f])
    assert assessments[0].risk_vector.impact.evidence_state == EvidenceState.UNKNOWN
    assert assessments[0].risk_vector.impact.value == 0

def test_traceability_and_confidence():
    f = Failure(
        failure_id="f-1", execution_id="ex-1", scenario_id="sc-1",
        category="TOOL_EXECUTION_FAILURE",
        evaluation_ids=["ev-1"],
        evidence_ids=["evi-1"]
    )
    engine = SeverityEngine()
    assessments = engine.assess([f])
    
    ass = assessments[0]
    assert "ev-1" in ass.evaluation_ids
    assert "evi-1" in ass.evidence_ids
    assert ass.execution_id == "ex-1"
    assert ass.scenario_id == "sc-1"
    assert ass.confidence == Confidence.HIGH
    assert ass.methodology_version == "1.0.0"

def test_no_reliability_score():
    f = Failure(
        failure_id="f-1", execution_id="ex-1", scenario_id="sc-1",
        category="TOOL_EXECUTION_FAILURE"
    )
    engine = SeverityEngine()
    assessments = engine.assess([f])
    # Ensure no score or weight attribute exists on the output model
    assert not hasattr(assessments[0], "score")
    assert not hasattr(assessments[0], "reliability")
