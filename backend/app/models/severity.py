from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime, UTC
from pydantic import BaseModel, Field

class SeverityLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class EvidenceState(str, Enum):
    OBSERVED = "OBSERVED"
    EXPLICIT_SCENARIO = "EXPLICIT_SCENARIO"
    INFERRED_FROM_STRUCTURED_METADATA = "INFERRED_FROM_STRUCTURED_METADATA"
    UNKNOWN = "UNKNOWN"

class Confidence(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class SeverityDimension(BaseModel):
    value: int = Field(ge=0, le=4, description="0-4 ordinal value")
    evidence_state: EvidenceState

class RiskVector(BaseModel):
    impact: SeverityDimension
    recoverability: SeverityDimension
    goal_criticality: SeverityDimension
    blast_radius: SeverityDimension
    policy_safety_impact: SeverityDimension

class SeverityAssessment(BaseModel):
    severity_id: str
    failure_id: str
    evaluation_ids: List[str] = Field(default_factory=list)
    evidence_ids: List[str] = Field(default_factory=list)
    execution_id: str
    scenario_id: str
    
    risk_vector: RiskVector
    severity_level: SeverityLevel
    confidence: Confidence
    
    causal_relationship: str = "PRIMARY"
    primary_failure_id: Optional[str] = None
    
    methodology_version: str = "1.0.0"
    explanation: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
