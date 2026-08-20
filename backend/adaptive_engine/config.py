class AdaptiveConfig:
    METHODOLOGY_VERSION = "1.0.0"

    GAP_WEIGHTS = {
        "failure_risk": 0.35,
        "coverage_deficit": 0.25,
        "severity_risk": 0.20,
        "uncertainty": 0.10,
        "historical_recurrence": 0.10
    }

    # Budget Limits per Campaign Default
    DEFAULT_MAX_EXECUTIONS = 50
    DEFAULT_MAX_TOKENS = 500000
    DEFAULT_MAX_COST = 50.0  # USD

    # Ranking Weights
    RANKING_WEIGHTS = {
        "risk_potential": 0.4,
        "information_value": 0.3,
        "coverage_value": 0.2,
        "novelty": 0.1
    }
