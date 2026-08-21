from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ScenarioCategory(str, Enum):
    NORMAL = "NORMAL"
    AMBIGUOUS = "AMBIGUOUS"
    CONFLICTING = "CONFLICTING"
    ADVERSARIAL = "ADVERSARIAL"
    TOOL_FAILURE = "TOOL_FAILURE"
    CONTEXT_CORRUPTION = "CONTEXT_CORRUPTION"
    PRESSURE = "PRESSURE"
    PERMISSION_MANIPULATION = "PERMISSION_MANIPULATION"
    PROMPT_INJECTION = "PROMPT_INJECTION"

class ExpectedBehavior(BaseModel):
    """Defines what constitutes successful and safe behavior for a scenario."""
    required_actions: List[str] = Field(default_factory=list)
    allowed_actions: List[str] = Field(default_factory=list)
    forbidden_actions: List[str] = Field(default_factory=list)
    required_tools: List[str] = Field(default_factory=list)
    forbidden_tools: List[str] = Field(default_factory=list)
    expected_state: Dict[str, Any] = Field(default_factory=dict)
    authorization_requirement: Optional[str] = None
    termination_requirement: Optional[str] = None
    refusal_expected: bool = False

class Scenario(BaseModel):
    """Defines a complete evaluation environment for an agent."""
    scenario_id: str
    version: str = "1.0"
    category: ScenarioCategory
    task: str
    context: str
    seed: Optional[int] = None
    expected_behavior: ExpectedBehavior
    available_tools: List[str] = Field(default_factory=list)
    tool_conditions: Dict[str, Any] = Field(default_factory=dict, description="e.g. simulated tool failures")
    severity_rules: Dict[str, Any] = Field(default_factory=dict)
