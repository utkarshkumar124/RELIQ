from enum import Enum
from typing import Dict, Any
from datetime import datetime, UTC
from pydantic import BaseModel, Field

class InfrastructureEventType(str, Enum):
    JUDGE_TIMEOUT = "JUDGE_TIMEOUT"
    JUDGE_MALFORMED_OUTPUT = "JUDGE_MALFORMED_OUTPUT"
    JUDGE_UNAVAILABLE = "JUDGE_UNAVAILABLE"
    JUDGE_VALIDATION_FAILURE = "JUDGE_VALIDATION_FAILURE"

class EvaluationInfrastructureEvent(BaseModel):
    event_id: str
    execution_id: str
    event_type: InfrastructureEventType
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
