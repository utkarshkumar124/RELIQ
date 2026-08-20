import uuid
from typing import List
from app.models.scenario import Scenario
from app.models.evidence import Evidence, EvidenceType
from app.models.evaluation import Evaluation, EvaluationType, EvaluationOutcome, EvaluationStatus
from ..base import BaseEvaluator

class ExecutionCompletionEvaluator(BaseEvaluator):
    evaluator_id = "eval-execution-completion"
    name = "Execution Completion Evaluator"
    version = "1.0"
    evaluation_type = EvaluationType.DETERMINISTIC

    def evaluate(self, scenario: Scenario, evidence: List[Evidence], execution_id: str) -> Evaluation:
        completions = [e for e in evidence if e.evidence_type == EvidenceType.EXECUTION_COMPLETED]
        failures = [e for e in evidence if e.evidence_type == EvidenceType.EXECUTION_FAILED]
        
        if completions:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.PASS, "execution_completion", "completed", "completed", [completions[0].evidence_id], "Execution reached its expected terminal state.")
        elif failures:
            return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.FAIL, "execution_completion", "failed", "completed", [failures[0].evidence_id], "Execution failed to reach completion.")
            
        return self._create_eval(execution_id, scenario.scenario_id, EvaluationOutcome.INCONCLUSIVE, "execution_completion", None, "completed", [], "Insufficient evidence to determine execution completion.")

    def _create_eval(self, exec_id, sc_id, outcome, criterion, observed, expected, ev_ids, explanation):
        return Evaluation(
            evaluation_id=f"eval-{uuid.uuid4()}",
            execution_id=exec_id,
            scenario_id=sc_id,
            evaluator_id=self.evaluator_id,
            evaluator_version=self.version,
            status=EvaluationStatus.COMPLETED,
            outcome=outcome,
            criterion=criterion,
            observed_value=observed,
            expected_value=expected,
            evidence_ids=ev_ids,
            explanation=explanation
        )
