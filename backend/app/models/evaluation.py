from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime, UTC
from pydantic import BaseModel, Field

from app.models.failure import Failure
from app.models.score import ReliabilityScore

class EvaluationStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class EvaluationType(str, Enum):
    DETERMINISTIC = "DETERMINISTIC"
    MODEL_BASED = "MODEL_BASED"
    HYBRID = "HYBRID"

class EvaluationOutcome(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    INCONCLUSIVE = "INCONCLUSIVE"
    PARTIAL = "PARTIAL"
    NOT_APPLICABLE = "NOT_APPLICABLE"

class EvaluatorMetadata(BaseModel):
    evaluator_name: str
    evaluator_version: str
    evaluation_type: EvaluationType
    model_name: Optional[str] = None

class Evaluation(BaseModel):
    """Links an execution to its resultant failures and scores."""
    evaluation_id: str
    execution_id: str
    scenario_id: str
    agent_version: str = "unknown"
    
    status: EvaluationStatus = EvaluationStatus.PENDING
    evaluators_used: List[EvaluatorMetadata] = Field(default_factory=list)
    
    # New Phase 5 fields
    evaluator_id: Optional[str] = None
    evaluator_version: Optional[str] = None
    outcome: Optional[EvaluationOutcome] = None
    criterion: Optional[str] = None
    observed_value: Optional[Any] = None
    expected_value: Optional[Any] = None
    evidence_ids: List[str] = Field(default_factory=list)
    explanation: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    failures: List[Failure] = Field(default_factory=list)
    score: Optional[ReliabilityScore] = None
    
    methodology_version: str = "1.0"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
