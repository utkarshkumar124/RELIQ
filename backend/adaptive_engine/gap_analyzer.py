import uuid
from typing import List, Dict
from app.models.reliability import AggregateReliability
from app.models.adaptive import EvaluationGap
from adaptive_engine.config import AdaptiveConfig

class GapAnalyzer:
    def __init__(self):
        self.config = AdaptiveConfig()

    def analyze(self, reliability: AggregateReliability) -> List[EvaluationGap]:
        gaps = []
        

        # Determine gap priorities per dimension
        for dim_score in reliability.dimension_scores:
            n = dim_score.metrics.n_total
            
            # Uncertainty = ratio of inconclusives
            uncertainty_val = (dim_score.metrics.i_count / n) if n > 0 else 0.0
            
            # Severity Risk (mocked via metadata if present, else 0.0 for this scope)
            # In a full system, this queries the Severity Engine assessments
            severity_risk_val = dim_score.metadata.get("severity_risk_proxy", 0.0) if hasattr(dim_score, "metadata") else 0.0
            
            # Historical Recurrence (mocked via metadata if present)
            historical_val = dim_score.metadata.get("historical_recurrence_proxy", 0.0) if hasattr(dim_score, "metadata") else 0.0
            
            # Failure Risk
            failure_risk_val = 1.0 - dim_score.reliability_score if dim_score.reliability_score is not None else 0.0
            
            # Coverage Deficit
            coverage_val = 1.0 - dim_score.metrics.coverage
            
            prio = (
                self.config.GAP_WEIGHTS["failure_risk"] * failure_risk_val +
                self.config.GAP_WEIGHTS["coverage_deficit"] * coverage_val +
                self.config.GAP_WEIGHTS["severity_risk"] * severity_risk_val +
                self.config.GAP_WEIGHTS["uncertainty"] * uncertainty_val +
                self.config.GAP_WEIGHTS["historical_recurrence"] * historical_val
            )
            
            if prio > 0.0:
                gaps.append(EvaluationGap(
                    gap_id=f"gap-{uuid.uuid4()}",
                    dimension=dim_score.dimension_name,
                    reason=f"Priority {prio:.3f} across {n} samples.",
                    priority=prio,
                    methodology_version=self.config.METHODOLOGY_VERSION
                ))
                
        return sorted(gaps, key=lambda g: g.priority, reverse=True)
