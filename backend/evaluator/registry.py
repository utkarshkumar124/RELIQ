from typing import Dict, List
from .base import BaseEvaluator

class EvaluatorNotFound(Exception):
    pass

class DuplicateEvaluator(Exception):
    pass

class EvaluatorRegistry:
    def __init__(self):
        self._evaluators: Dict[str, BaseEvaluator] = {}

    def register_evaluator(self, evaluator: BaseEvaluator):
        if evaluator.evaluator_id in self._evaluators:
            raise DuplicateEvaluator(f"Evaluator '{evaluator.evaluator_id}' already registered.")
        self._evaluators[evaluator.evaluator_id] = evaluator

    def get_evaluator(self, evaluator_id: str) -> BaseEvaluator:
        if evaluator_id not in self._evaluators:
            raise EvaluatorNotFound(f"Evaluator '{evaluator_id}' not found.")
        return self._evaluators[evaluator_id]

    def list_evaluators(self) -> List[str]:
        return list(self._evaluators.keys())
        
    def get_all(self) -> List[BaseEvaluator]:
        return list(self._evaluators.values())
