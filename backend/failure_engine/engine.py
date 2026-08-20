from typing import List
from app.models.scenario import Scenario
from app.models.evaluation import Evaluation
from app.models.failure import Failure
from .detector import FailureDetector
from .deduplicator import FailureDeduplicator

class FailureEngine:
    def __init__(self):
        self.detector = FailureDetector()
        self.deduplicator = FailureDeduplicator()

    def process(self, scenario: Scenario, evaluations: List[Evaluation]) -> List[Failure]:
        detected_failures = self.detector.detect(scenario, evaluations)
        deduplicated = self.deduplicator.deduplicate(detected_failures)
        return deduplicated
