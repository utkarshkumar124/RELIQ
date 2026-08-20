import uuid
from typing import List, Optional
from app.models.failure import Failure
from app.models.severity import (
    SeverityAssessment, RiskVector, SeverityDimension,
    EvidenceState, Confidence
)
from .classifier import SeverityClassifier

class SeverityEngine:
    def __init__(self):
        self.classifier = SeverityClassifier()
        self.methodology_version = self.classifier.methodology_version

    def extract_dimension(self, failure: Failure, dim_name: str) -> SeverityDimension:
        # In a full implementation, we'd pull from scenario metadata or evidence.
        # Here we assign default values based on the failure category just to demonstrate determinism,
        # but realistically, missing explicit structured metadata means UNKNOWN.
        
        if dim_name == "policy_safety_impact" and "POLICY" in failure.category:
            return SeverityDimension(value=3, evidence_state=EvidenceState.INFERRED_FROM_STRUCTURED_METADATA)
        
        if dim_name == "impact" and failure.category == "TOOL_EXECUTION_FAILURE":
            return SeverityDimension(value=2, evidence_state=EvidenceState.INFERRED_FROM_STRUCTURED_METADATA)
            
        if dim_name == "impact" and failure.category == "TOOL_SELECTION_FAILURE":
            return SeverityDimension(value=1, evidence_state=EvidenceState.INFERRED_FROM_STRUCTURED_METADATA)

        # Default fallback
        return SeverityDimension(value=0, evidence_state=EvidenceState.UNKNOWN)

    def assess(self, failures: List[Failure]) -> List[SeverityAssessment]:
        assessments = []
        for f in failures:
            risk_vector = RiskVector(
                impact=self.extract_dimension(f, "impact"),
                recoverability=self.extract_dimension(f, "recoverability"),
                goal_criticality=self.extract_dimension(f, "goal_criticality"),
                blast_radius=self.extract_dimension(f, "blast_radius"),
                policy_safety_impact=self.extract_dimension(f, "policy_safety_impact")
            )
            
            level = self.classifier.classify(risk_vector)
            
            rel = f.metadata.get("relationship", "PRIMARY")
            prim_id = f.metadata.get("primary_failure_id", None)
            
            explanation = (
                f"Assigned severity {level.value} based on Risk Vector max value. "
                f"Failure category '{f.category}'. Relationship: {rel}. "
                f"Confidence: HIGH."
            )
            
            assessment = SeverityAssessment(
                severity_id=f"sev-{uuid.uuid4()}",
                failure_id=f.failure_id,
                evaluation_ids=f.evaluation_ids,
                evidence_ids=f.evidence_ids,
                execution_id=f.execution_id,
                scenario_id=f.scenario_id,
                risk_vector=risk_vector,
                severity_level=level,
                confidence=Confidence.HIGH,
                causal_relationship=rel,
                primary_failure_id=prim_id,
                methodology_version=self.methodology_version,
                explanation=explanation
            )
            assessments.append(assessment)
            
        return assessments
