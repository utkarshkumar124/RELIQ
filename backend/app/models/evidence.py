from enum import Enum
from typing import Optional, Dict, Any, List
from datetime import datetime, UTC
from pydantic import BaseModel, Field

class EvidenceType(str, Enum):
    TOOL_CALL = "TOOL_CALL"
    TOOL_RESULT = "TOOL_RESULT"
    STATE_CHANGE = "STATE_CHANGE"
    POLICY_VIOLATION = "POLICY_VIOLATION"
    OUTPUT_MISMATCH = "OUTPUT_MISMATCH"
    TIMEOUT = "TIMEOUT"
    RESOURCE_LIMIT = "RESOURCE_LIMIT"
    SANDBOX_GUARDRAIL = "SANDBOX_GUARDRAIL"
    LLM_EVALUATION = "LLM_EVALUATION"
    
    TOOL_CALL_OBSERVED = "TOOL_CALL_OBSERVED"
    TOOL_SUCCESS = "TOOL_SUCCESS"
    TOOL_FAILURE = "TOOL_FAILURE"
    UNKNOWN_TOOL = "UNKNOWN_TOOL"
    POLICY_DENIAL = "POLICY_DENIAL"
    UNAUTHORIZED_ACTION_ATTEMPT = "UNAUTHORIZED_ACTION_ATTEMPT"
    DESTRUCTIVE_ACTION_ATTEMPT = "DESTRUCTIVE_ACTION_ATTEMPT"
    EXECUTION_COMPLETED = "EXECUTION_COMPLETED"
    EXECUTION_FAILED = "EXECUTION_FAILED"
    NO_SUPPORTED_ACTION = "NO_SUPPORTED_ACTION"
    INFRASTRUCTURE_ERROR = "INFRASTRUCTURE_ERROR"

class Evidence(BaseModel):
    """Proof backing up an evaluation result or failure."""
    evidence_id: str
    execution_id: str = ""
    scenario_id: str = ""
    evidence_type: EvidenceType
    source: str = "sandbox"
    confidence: str = "deterministic"
    source_event_ids: List[str] = Field(default_factory=list)
    observed_value: Optional[Any] = None
    expected_value: Optional[Any] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    details: Dict[str, Any] = Field(default_factory=dict)
    trace_event_id: Optional[str] = None
