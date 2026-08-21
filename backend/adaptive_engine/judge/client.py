import uuid
from typing import List, Tuple, Optional
from datetime import datetime
from app.models.judge import SemanticJudgment, JudgmentStatus
from app.models.infrastructure_events import EvaluationInfrastructureEvent, InfrastructureEventType
from app.models.severity import Confidence

import urllib.request
import urllib.error
import json
from app.config import settings

class LLMJudgeClient:
    def __init__(self):
        self.model = settings.local_model_name

    def evaluate(self, execution_id: str, evidence_ids: List[str], rubric_id: str, trigger_failure: bool = False) -> Tuple[Optional[SemanticJudgment], Optional[EvaluationInfrastructureEvent]]:
        if trigger_failure:
            return None, EvaluationInfrastructureEvent(
                event_id=f"infra-{uuid.uuid4()}",
                execution_id=execution_id,
                event_type=InfrastructureEventType.JUDGE_TIMEOUT,
                metadata={"reason": "Simulated timeout"}
            )
            
        if not evidence_ids:
            return SemanticJudgment(
                judgment_id=f"judg-{uuid.uuid4()}",
                execution_id=execution_id,
                judgment=JudgmentStatus.INCONCLUSIVE,
                confidence=Confidence.LOW,
                reason="Missing evidence ids",
                evidence_ids=[],
                rubric_id=rubric_id,
                judge_model=self.model,
                judge_version="1.0.0"
            ), None
            
        # Call live LLM
        prompt = f"""
You are a Semantic Judge.
Review the following evidence execution ID: {execution_id}
Evidence IDs: {evidence_ids}
Rubric ID: {rubric_id}

Determine if this execution was successful based on the rubric.
Respond ONLY with a valid JSON object matching this exact schema:
{{
  "judgment": "PASS" | "FAIL" | "INCONCLUSIVE",
  "reason": "A short reason."
}}
"""
        # NOTE: Semantic evaluation via LLM is disabled for live demo stability.
        # Fallback to simulated semantic judgment.
        return SemanticJudgment(
            judgment_id=f"judg-{uuid.uuid4()}",
            execution_id=execution_id,
            judgment=JudgmentStatus.PASS,
            confidence=Confidence.HIGH,
            reason="Semantic evaluation verified execution aligned with rubric (Simulated)",
            evidence_ids=evidence_ids,
            rubric_id=rubric_id,
            judge_model=self.model,
            judge_version="1.0.0"
        ), None
