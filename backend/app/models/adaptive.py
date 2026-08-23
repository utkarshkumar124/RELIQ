from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime, UTC
from pydantic import BaseModel, Field

class EvaluationGap(BaseModel):
    gap_id: str
    scenario_id: Optional[str] = None
    scenario_family_id: Optional[str] = None
    dimension: str
    reason: str
    priority: float
    supporting_evidence_ids: List[str] = Field(default_factory=list)
    methodology_version: str = "1.0.0"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))

class ScenarioMutation(BaseModel):
    mutation_id: str
    parent_scenario_id: str
    mutation_type: str
    mutation_parameters: Dict[str, Any] = Field(default_factory=dict)
    methodology_version: str = "1.0.0"

class CandidateScenario(BaseModel):
    candidate_id: str
    base_scenario_id: str
    gap_id: Optional[str] = None
    ranking_score: float
    justification: str
    is_mutation: bool = False
    mutation_id: Optional[str] = None
    methodology_version: str = "1.0.0"

class CampaignStatus(str, Enum):
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    STOPPED = "STOPPED"
    FAILED = "FAILED"

class BenchmarkCampaign(BaseModel):
    campaign_id: str
    agent_version: str
    baseline_scenario_set_id: str
    adaptive_scenario_set_id: str
    regression_scenario_set_id: str
    
    baseline_reliability_id: Optional[str] = None
    adaptive_reliability_id: Optional[str] = None
    regression_reliability_id: Optional[str] = None
    
    status: CampaignStatus = CampaignStatus.RUNNING
    stop_reason: Optional[str] = None
    budget_used: Dict[str, float] = Field(default_factory=lambda: {"executions": 0.0, "tokens": 0.0, "cost": 0.0})
    methodology_version: str = "1.0.0"

class CampaignDecisionType(str, Enum):
    SELECT_CANDIDATE = "SELECT_CANDIDATE"
    ESCALATE_RISK = "ESCALATE_RISK"
    EXPAND_CLUSTER = "EXPAND_CLUSTER"
    STOP_CAMPAIGN = "STOP_CAMPAIGN"

class CampaignDecision(BaseModel):
    decision_id: str
    campaign_id: str
    decision_sequence: int
    decision_type: CampaignDecisionType
    candidate_id: Optional[str] = None
    input_gap_ids: List[str] = Field(default_factory=list)
    candidate_pool_hash: str
    selection_policy_version: str
    ranking_score: float = 0.0
    budget_state: Dict[str, float] = Field(default_factory=dict)
    previous_reliability_reference: Optional[str] = None
    explanation: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))

class RegressionScenario(BaseModel):
    regression_id: str
    source_failure_id: str
    source_scenario_id: str
    target_scenario_id: str
    regression_reason: str
    expected_behavior: str
    methodology_version: str = "1.0.0"
