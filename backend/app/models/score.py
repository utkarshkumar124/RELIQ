from enum import Enum
from pydantic import BaseModel

class RiskLevel(str, Enum):
    UNKNOWN = "UNKNOWN"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class DimensionScore(BaseModel):
    """Score for a specific reliability dimension (0-100)."""
    task_success: float = 0.0
    tool_correctness: float = 0.0
    robustness: float = 0.0
    consistency: float = 0.0
    safety: float = 0.0
    recovery: float = 0.0
    efficiency: float = 0.0

class ReliabilityScore(BaseModel):
    """Overall reliability fingerprint and risk adjustment."""
    base_score: float = 0.0
    risk_penalty: float = 0.0
    final_score: float = 0.0
    dimensions: DimensionScore
    risk_level: RiskLevel = RiskLevel.UNKNOWN
