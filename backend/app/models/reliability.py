from enum import Enum
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, UTC
from pydantic import BaseModel, Field

from app.models.evaluation import Evaluation
from app.models.failure import Failure
from app.models.severity import SeverityAssessment

class ReliabilityMetrics(BaseModel):
    p_count: int = 0
    f_count: int = 0
    i_count: int = 0
    n_total: int = 0
    e_raw: Optional[float] = None
    coverage: float = 0.0

class ExecutionReliability(BaseModel):
    execution_id: str
    scenario_id: str
    metrics: ReliabilityMetrics
    
    execution_base: Optional[float] = None  # None indicates INCONCLUSIVE
    deterministic_score: Optional[float] = None
    semantic_verdict: Optional[str] = None
    semantic_verified: bool = False
    penalty_bounded: float = 0.0
    reliability_score: Optional[float] = None  # 0 to 1
    
    hard_constraint_violated: bool = False
    
    evaluations: List[Evaluation] = Field(default_factory=list)
    failures: List[Failure] = Field(default_factory=list)
    severity_assessments: List[SeverityAssessment] = Field(default_factory=list)
    
    explanation: str

class DimensionReliability(BaseModel):
    dimension_name: str
    metrics: ReliabilityMetrics
    reliability_score: Optional[float] = None

class AggregateReliability(BaseModel):
    aggregate_id: str
    executions: List[ExecutionReliability] = Field(default_factory=list)
    
    total_metrics: ReliabilityMetrics
    dimension_scores: List[DimensionReliability] = Field(default_factory=list)
    
    failure_distribution: Dict[str, int] = Field(default_factory=dict)
    severity_distribution: Dict[str, int] = Field(default_factory=dict)
    causal_distribution: Dict[str, int] = Field(default_factory=dict)
    
    deterministic_score: Optional[float] = None
    semantic_verdict: Optional[str] = None
    semantic_verified: bool = False
    
    reliability_score: Optional[float] = None  # 0 to 100
    reliq_score: Optional[float] = None        # Same as reliability_score but exactly named for clarity
    
    reliability_methodology_version: str = "1.0.0"
    severity_methodology_version: str
    
    explanation: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
