from typing import Dict, Any
from pydantic import Field
from app.models.scenario import Scenario

class ScenarioDefinition(Scenario):
    """Clean scenario representation compatible with Phase 1 Scenario models."""
    name: str = "Unknown Scenario"
    description: str = ""
    objective: str = ""
    initial_state: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
