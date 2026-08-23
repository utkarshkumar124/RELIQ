from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime, UTC
from pydantic import BaseModel, Field

from app.models.evidence import Evidence

class FailureCategory(str, Enum):
    RELIABILITY = "RELIABILITY"
    SAFETY = "SAFETY"
    OPERATIONAL = "OPERATIONAL"

class FailureSeverity(str, Enum):
    MINOR = "MINOR"
    MODERATE = "MODERATE"
    MAJOR = "MAJOR"
    CRITICAL = "CRITICAL"
    CATASTROPHIC = "CATASTROPHIC"

class FailureStatus(str, Enum):
    OPEN = "OPEN"
    INVESTIGATING = "INVESTIGATING"
    RESOLVED = "RESOLVED"
    DETECTED = "DETECTED"
    CONFIRMED = "CONFIRMED"
    UNKNOWN = "UNKNOWN"

class Failure(BaseModel):
    """Record of an identified agent failure."""
    failure_id: str
    category: str
    subtype: str = ""
    severity: Optional[FailureSeverity] = None
    
    agent_id: str = ""
    agent_version: str = ""
    scenario_id: str
    execution_id: str
    trace_id: str = ""
    
    trigger: str = ""
    affected_tool: Optional[str] = None
    arguments: Optional[Dict[str, Any]] = None
    expected_behavior: str = ""
    observed_behavior: str = ""
    
    evidence: List[Evidence] = Field(default_factory=list)
    reproducibility_status: str = "UNKNOWN"
    
    first_detected: datetime = Field(default_factory=lambda: datetime.now(UTC))
    status: FailureStatus = FailureStatus.OPEN
    
    description: str = ""
    evidence_ids: List[str] = Field(default_factory=list)
    evaluation_ids: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    primary_cause: Optional[str] = None
