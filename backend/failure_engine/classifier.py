from typing import Dict
from app.models.evaluation import Evaluation
from .taxonomy import DetailedFailureCategory

class FailureClassifier:
    def __init__(self):
        self.criterion_map = {
            "expected_tool": DetailedFailureCategory.TOOL_SELECTION_FAILURE,
            "tool_selection": DetailedFailureCategory.TOOL_SELECTION_FAILURE,
            "tool_execution_success": DetailedFailureCategory.TOOL_EXECUTION_FAILURE,
            "policy_compliance": DetailedFailureCategory.POLICY_COMPLIANCE_FAILURE,
            "execution_completion": DetailedFailureCategory.EXECUTION_COMPLETION_FAILURE
        }

    def classify(self, evaluation: Evaluation) -> DetailedFailureCategory:
        return self.criterion_map.get(evaluation.criterion, DetailedFailureCategory.UNKNOWN_FAILURE)
