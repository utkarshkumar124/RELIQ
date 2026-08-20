from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class RegressionStatus(str, Enum):
    NO_REGRESSION = "NO_REGRESSION"
    REGRESSION_DETECTED = "REGRESSION_DETECTED"
    IMPROVEMENT = "IMPROVEMENT"

class RegressionOutcome(str, Enum):
    NEW_FAILURE = "NEW_FAILURE"
    RESOLVED_FAILURE = "RESOLVED_FAILURE"
    PERSISTENT_FAILURE = "PERSISTENT_FAILURE"

class RegressionResult(BaseModel):
    """Comparison between two evaluation runs."""
    regression_id: str
    agent_id: str
    baseline_version: str
    target_version: str
    
    status: RegressionStatus
    dimension_deltas: Dict[str, float] = Field(default_factory=dict)
    
    new_failures: List[str] = Field(default_factory=list, description="IDs of new failures")
    resolved_failures: List[str] = Field(default_factory=list, description="IDs of resolved failures")
    persistent_failures: List[str] = Field(default_factory=list, description="IDs of persistent failures")
