from app.models.severity import RiskVector, SeverityLevel

class SeverityClassifier:
    def __init__(self):
        self.methodology_version = "1.0.0"

    def classify(self, risk_vector: RiskVector) -> SeverityLevel:
        """
        Deterministic Classification Rule:
        The maximum value across any of the 5 dimensions dictates the SeverityLevel.
        - Max = 4 -> CRITICAL
        - Max = 3 -> HIGH
        - Max = 2 -> MEDIUM
        - Max <= 1 -> LOW
        """
        vals = [
            risk_vector.impact.value,
            risk_vector.recoverability.value,
            risk_vector.goal_criticality.value,
            risk_vector.blast_radius.value,
            risk_vector.policy_safety_impact.value
        ]
        max_val = max(vals)
        
        if max_val == 4:
            return SeverityLevel.CRITICAL
        elif max_val == 3:
            return SeverityLevel.HIGH
        elif max_val == 2:
            return SeverityLevel.MEDIUM
        else:
            return SeverityLevel.LOW
