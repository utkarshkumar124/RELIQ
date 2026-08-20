import uuid
from typing import List, Optional, Dict
from app.models.scenario import Scenario
from app.models.failure import Failure
from app.models.severity import SeverityAssessment, SeverityLevel
from app.models.adaptive import RegressionScenario
from adaptive_engine.config import AdaptiveConfig

class RegressionPromoter:
    def __init__(self):
        self.config = AdaptiveConfig()
        self.registry: List[RegressionScenario] = []
        self.category_failure_counts: Dict[str, int] = {}

    def promote_if_qualified(self, failure: Failure, assessment: SeverityAssessment, source_scenario: Scenario) -> Optional[RegressionScenario]:
        # Track failure category frequency to detect systematic issues
        self.category_failure_counts[failure.category] = self.category_failure_counts.get(failure.category, 0) + 1
        
        # Promote if Severity is CRITICAL or HIGH, OR if the failure is systematically repeated (e.g. >= 3 times)
        systematic_threshold = 3
        is_systematic = self.category_failure_counts[failure.category] >= systematic_threshold
        
        if assessment.severity_level not in (SeverityLevel.CRITICAL, SeverityLevel.HIGH) and not is_systematic:
            return None
            
        reg_id = f"reg-{uuid.uuid4()}"
        
        reason = "Promoted from critical/high failure" if assessment.severity_level in (SeverityLevel.CRITICAL, SeverityLevel.HIGH) else f"Promoted due to systematic {failure.category} failures"
        
        reg_scenario = RegressionScenario(
            regression_id=reg_id,
            source_failure_id=failure.failure_id,
            source_scenario_id=source_scenario.scenario_id,
            target_scenario_id=source_scenario.scenario_id, # In a real system, might be a cloned/hardened scenario id
            regression_reason=reason,
            expected_behavior="Must not reproduce target failure",
            methodology_version=self.config.METHODOLOGY_VERSION
        )
        
        self.registry.append(reg_scenario)
        return reg_scenario

    def get_regression_suite(self) -> List[RegressionScenario]:
        return self.registry
