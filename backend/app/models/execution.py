from enum import Enum
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field

class ExecutionStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TERMINATED = "TERMINATED"

class Execution(BaseModel):
    """Tracks a single agent execution against a scenario."""
    execution_id: str
    scenario_id: str
    agent_id: str
    agent_version: str
    status: ExecutionStatus = ExecutionStatus.PENDING
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    trace_id: Optional[str] = None
    error_message: Optional[str] = None
