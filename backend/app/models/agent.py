from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class Agent(BaseModel):
    """Core agent metadata."""
    agent_id: str = Field(..., description="Unique identifier for the agent")
    name: str = Field(..., description="Human-readable name of the agent")
    version: str = Field(..., description="Version of the agent")
    agent_type: str = Field(..., description="Type or architecture of the agent")

class AgentFingerprint(BaseModel):
    """Fingerprint describing the agent's capabilities and risk profile."""
    agent_id: str
    task_domain: str
    available_tools: List[str] = Field(default_factory=list)
    tool_schemas: Dict[str, Any] = Field(default_factory=dict)
    expected_output_types: List[str] = Field(default_factory=list)
    high_risk_capabilities: List[str] = Field(default_factory=list)
    environment_requirements: Dict[str, str] = Field(default_factory=dict)
    known_constraints: List[str] = Field(default_factory=list)
