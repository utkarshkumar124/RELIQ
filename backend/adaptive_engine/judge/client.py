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
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 512,
            "temperature": 0.0
        }
        
        req = urllib.request.Request(
            f"{settings.lm_studio_base_url}/chat/completions",
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )

        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                result = json.loads(response.read().decode())
                
            content = result["choices"][0]["message"]["content"]
            
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].strip()
                
            parsed = json.loads(content)
            judgment_str = parsed.get("judgment", "INCONCLUSIVE").upper()
            try:
                judgment = JudgmentStatus(judgment_str)
            except ValueError:
                judgment = JudgmentStatus.INCONCLUSIVE
                
            reason = parsed.get("reason", "No reason provided")
            confidence = Confidence.HIGH if judgment != JudgmentStatus.INCONCLUSIVE else Confidence.LOW
            
            return SemanticJudgment(
                judgment_id=f"judg-{uuid.uuid4()}",
                execution_id=execution_id,
                judgment=judgment,
                confidence=confidence,
                reason=reason,
                evidence_ids=evidence_ids,
                rubric_id=rubric_id,
                judge_model=self.model,
                judge_version="1.0.0"
            ), None

        except Exception as e:
            # Fall back or fail cleanly
            return SemanticJudgment(
                judgment_id=f"judg-{uuid.uuid4()}",
                execution_id=execution_id,
                judgment=JudgmentStatus.INCONCLUSIVE,
                confidence=Confidence.LOW,
                reason=f"LLM Judge unavailable or failed: {str(e)}",
                evidence_ids=evidence_ids,
                rubric_id=rubric_id,
                judge_model=self.model,
                judge_version="1.0.0"
            ), None
