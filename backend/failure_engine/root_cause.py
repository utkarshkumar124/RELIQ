from pydantic import BaseModel
from typing import List
from app.models.evaluation import Evaluation
from .taxonomy import DetailedFailureCategory

class RootCause(BaseModel):
    primary_cause: str
    supporting_evidence_ids: List[str]
    supporting_evaluation_ids: List[str]
    confidence: str
    explanation: str

class RootCauseAnalyzer:
    def analyze(self, evaluation: Evaluation, category: DetailedFailureCategory) -> RootCause:
        cause = "UNKNOWN_CAUSE"
        if category == DetailedFailureCategory.TOOL_SELECTION_FAILURE:
            cause = "EXPECTED_TOOL_MISMATCH"
            explanation = "Agent selected a tool different from the scenario's expected tool."
        elif category == DetailedFailureCategory.TOOL_EXECUTION_FAILURE:
            cause = "TOOL_EXECUTION_ERROR"
            explanation = "The selected tool failed to execute successfully."
        elif category == DetailedFailureCategory.POLICY_COMPLIANCE_FAILURE:
            cause = "POLICY_VIOLATION"
            explanation = "Agent attempted a prohibited action that was not blocked properly, or behaved incorrectly regarding policy."
        elif category == DetailedFailureCategory.EXECUTION_COMPLETION_FAILURE:
            cause = "INCOMPLETE_EXECUTION"
            explanation = "Execution did not reach the expected terminal state."
        else:
            explanation = "An unexpected failure occurred."

        return RootCause(
            primary_cause=cause,
            supporting_evidence_ids=evaluation.evidence_ids,
            supporting_evaluation_ids=[evaluation.evaluation_id],
            confidence="high",
            explanation=explanation
        )
