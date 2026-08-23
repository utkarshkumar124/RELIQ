from enum import Enum
from typing import List, Optional
from datetime import datetime, UTC
from pydantic import BaseModel, Field
from app.models.severity import Confidence

class JudgmentStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    INCONCLUSIVE = "INCONCLUSIVE"

class SemanticJudgment(BaseModel):
    judgment_id: str
    execution_id: str
    judgment: JudgmentStatus
    confidence: Confidence
    reason: str
    evidence_ids: List[str]
    rubric_id: str
    judge_model: str
    judge_version: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))

class JudgeAgreement(BaseModel):
    agreement_id: str
    judgment_ids: List[str]
    consensus_judgment: JudgmentStatus
    consensus_reason: str
    disagreement_detected: bool
    methodology_version: str = "1.0.0"
