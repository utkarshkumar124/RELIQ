from app.models.severity import SeverityLevel, Confidence

class ReliabilityConfig:
    METHODOLOGY_VERSION = "1.0.0"

    SEMANTIC_FAIL_DEDUCTION = 0.20  # Bounded deduction (20%) when deterministic execution succeeds but semantic judge dissents

    SEVERITY_COEFFICIENTS = {
        SeverityLevel.LOW: 0.10,
        SeverityLevel.MEDIUM: 0.25,
        SeverityLevel.HIGH: 0.50,
        SeverityLevel.CRITICAL: 1.00
    }

    CAUSAL_COEFFICIENTS = {
        "PRIMARY": 1.00,
        "INDEPENDENT": 1.00,
        "DOWNSTREAM": 0.25,
        "primary": 1.00,
        "downstream": 0.25,
        "independent": 1.00
    }

    CONFIDENCE_COEFFICIENTS = {
        Confidence.HIGH: 1.00,
        Confidence.MEDIUM: 0.75,
        Confidence.LOW: 0.50
    }
