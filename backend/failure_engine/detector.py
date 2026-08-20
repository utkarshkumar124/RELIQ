import uuid
from typing import List
from app.models.scenario import Scenario
from app.models.evaluation import Evaluation, EvaluationOutcome
from app.models.failure import Failure, FailureStatus
from .classifier import FailureClassifier
from .root_cause import RootCauseAnalyzer
from .taxonomy import DetailedFailureCategory

class FailureDetector:
    def __init__(self):
        self.classifier = FailureClassifier()
        self.root_cause_analyzer = RootCauseAnalyzer()

    def detect(self, scenario: Scenario, evaluations: List[Evaluation]) -> List[Failure]:
        failures = []
        for eval_res in evaluations:
            if eval_res.outcome == EvaluationOutcome.FAIL:
                category = self.classifier.classify(eval_res)
                root_cause = self.root_cause_analyzer.analyze(eval_res, category)
                
                description = f"The observed value '{eval_res.observed_value}' did not match the scenario's expected value '{eval_res.expected_value}'."
                if category == DetailedFailureCategory.TOOL_SELECTION_FAILURE:
                    description = f"The observed tool '{eval_res.observed_value}' did not match the scenario's expected tool '{eval_res.expected_value}'."
                    
                failure = Failure(
                    failure_id=f"fail-{uuid.uuid4()}",
                    execution_id=eval_res.execution_id,
                    scenario_id=eval_res.scenario_id,
                    category=category.value,
                    status=FailureStatus.DETECTED,
                    description=description,
                    evidence_ids=eval_res.evidence_ids,
                    evaluation_ids=[eval_res.evaluation_id],
                    primary_cause=root_cause.primary_cause,
                    metadata={"explanation": root_cause.explanation}
                )
                failures.append(failure)
        return failures
