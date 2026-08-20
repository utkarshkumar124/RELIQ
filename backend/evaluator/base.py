from abc import ABC, abstractmethod
from typing import List
from app.models.scenario import Scenario
from app.models.evidence import Evidence
from app.models.evaluation import Evaluation, EvaluationType, EvaluationOutcome

class BaseEvaluator(ABC):
    evaluator_id: str
    name: str
    version: str
    evaluation_type: EvaluationType

    @abstractmethod
    def evaluate(self, scenario: Scenario, evidence: List[Evidence], execution_id: str) -> Evaluation:
        pass
