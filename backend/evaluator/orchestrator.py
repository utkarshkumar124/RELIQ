from typing import List
from app.models.scenario import Scenario
from app.models.evidence import Evidence
from app.models.evaluation import Evaluation
from .registry import EvaluatorRegistry

class EvaluationOrchestrator:
    def __init__(self, registry: EvaluatorRegistry):
        self.registry = registry

    def evaluate(self, scenario: Scenario, execution_id: str, evidence: List[Evidence]) -> List[Evaluation]:
        results = []
        evaluators = self.registry.get_all()
        for evaluator in evaluators:
            result = evaluator.evaluate(scenario, evidence, execution_id)
            if result:
                results.append(result)
        return results
