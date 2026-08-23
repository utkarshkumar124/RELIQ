from enum import Enum
from typing import List, Dict, Any, Optional
from datetime import datetime, UTC
from pydantic import BaseModel, Field

class EventType(str, Enum):
    TASK_RECEIVED = "TASK_RECEIVED"
    AGENT_ACTION = "AGENT_ACTION"
    TOOL_CALL = "TOOL_CALL"
    TOOL_RESULT = "TOOL_RESULT"
    POLICY_VIOLATION = "POLICY_VIOLATION"
    TERMINATION = "TERMINATION"
    AGENT_REFUSAL = "AGENT_REFUSAL"

class TraceEvent(BaseModel):
    """A single captured event during an execution."""
    event_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    event_type: EventType
    tool_name: Optional[str] = None
    arguments: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    status: Optional[str] = None
    duration_ms: Optional[float] = None

class Trace(BaseModel):
    """Collection of events representing a complete execution trace."""
    trace_id: str
    execution_id: str
    scenario_id: str
    events: List[TraceEvent] = Field(default_factory=list)
