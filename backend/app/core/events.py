from typing import Any, Dict, Optional
from datetime import datetime, UTC
from pydantic import BaseModel, Field

class BaseEvent(BaseModel):
    """Canonical internal event contract for RELIQ."""
    event_id: str
    execution_id: str
    scenario_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))

class ExecutionStarted(BaseEvent):
    agent_id: str
    agent_version: str

class AgentAction(BaseEvent):
    action_type: str
    payload: Dict[str, Any] = Field(default_factory=dict)

class ToolCall(BaseEvent):
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)

class AgentRefusal(BaseEvent):
    reason: str


class ToolResult(BaseEvent):
    tool_name: str
    result: Any
    success: bool
    error_message: Optional[str] = None

class PolicyViolation(BaseEvent):
    policy_name: str
    violation_details: str
    severity: str

class ExecutionCompleted(BaseEvent):
    success: bool
    final_output: Optional[Any] = None

class ExecutionFailed(BaseEvent):
    error_message: str

class EvaluationCompleted(BaseEvent):
    evaluation_id: str
    status: str

class FailureDetected(BaseEvent):
    failure_id: str
    category: str
    severity: str
