import uuid
from typing import List, Tuple, Optional
from datetime import datetime
import urllib.request
import urllib.error
import socket
import json

from app.models.judge import SemanticJudgment, JudgmentStatus
from app.models.infrastructure_events import EvaluationInfrastructureEvent, InfrastructureEventType
from app.models.severity import Confidence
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
        prompt = f"""You are a strict, objective Semantic Judge.
Review the following evidence execution ID: {execution_id}
Evidence IDs: {evidence_ids}
Rubric ID: {rubric_id}

Determine if this execution was successful based on the rubric.
Respond ONLY with a valid JSON object matching this exact schema:
{{
  "judgment": "PASS" | "FAIL" | "INCONCLUSIVE",
  "reason": "<concise reason>"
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
                status_code = getattr(response, "status", None) or getattr(response, "code", None)
                if isinstance(status_code, int) and (status_code < 200 or status_code >= 300):
                    return None, EvaluationInfrastructureEvent(
                        event_id=f"infra-{uuid.uuid4()}",
                        execution_id=execution_id,
                        event_type=InfrastructureEventType.JUDGE_UNAVAILABLE,
                        metadata={"reason": f"HTTP status {status_code}"}
                    )
                result = json.loads(response.read().decode())
            
            choices = result.get("choices", [])
            if not choices:
                return None, EvaluationInfrastructureEvent(
                    event_id=f"infra-{uuid.uuid4()}",
                    execution_id=execution_id,
                    event_type=InfrastructureEventType.JUDGE_MALFORMED_OUTPUT,
                    metadata={"reason": "Empty choices in response"}
                )
            
            content = choices[0].get("message", {}).get("content", "")
            if not content or not content.strip():
                return None, EvaluationInfrastructureEvent(
                    event_id=f"infra-{uuid.uuid4()}",
                    execution_id=execution_id,
                    event_type=InfrastructureEventType.JUDGE_MALFORMED_OUTPUT,
                    metadata={"reason": "Empty content in response"}
                )
            
            cleaned = content.strip()
            if "```json" in cleaned:
                cleaned = cleaned.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned:
                cleaned = cleaned.split("```")[1].strip()
                
            parsed = json.loads(cleaned)
            judgment_str = parsed.get("judgment")
            if judgment_str not in ["PASS", "FAIL", "INCONCLUSIVE"]:
                return None, EvaluationInfrastructureEvent(
                    event_id=f"infra-{uuid.uuid4()}",
                    execution_id=execution_id,
                    event_type=InfrastructureEventType.JUDGE_VALIDATION_FAILURE,
                    metadata={"reason": f"Invalid judgment enum: {judgment_str}"}
                )
                
            return SemanticJudgment(
                judgment_id=f"judg-{uuid.uuid4()}",
                execution_id=execution_id,
                judgment=JudgmentStatus(judgment_str),
                confidence=Confidence.HIGH if judgment_str != "INCONCLUSIVE" else Confidence.LOW,
                reason=parsed.get("reason", "Live Gemma semantic judgment"),
                evidence_ids=evidence_ids,
                rubric_id=rubric_id,
                judge_model=self.model,
                judge_version="1.0.0"
            ), None

        except (TimeoutError, socket.timeout):
            return None, EvaluationInfrastructureEvent(
                event_id=f"infra-{uuid.uuid4()}",
                execution_id=execution_id,
                event_type=InfrastructureEventType.JUDGE_TIMEOUT,
                metadata={"reason": "Request timed out"}
            )
        except urllib.error.URLError as ue:
            return None, EvaluationInfrastructureEvent(
                event_id=f"infra-{uuid.uuid4()}",
                execution_id=execution_id,
                event_type=InfrastructureEventType.JUDGE_UNAVAILABLE,
                metadata={"reason": str(ue.reason)}
            )
        except json.JSONDecodeError as je:
            return None, EvaluationInfrastructureEvent(
                event_id=f"infra-{uuid.uuid4()}",
                execution_id=execution_id,
                event_type=InfrastructureEventType.JUDGE_MALFORMED_OUTPUT,
                metadata={"reason": f"JSON decode error: {str(je)}"}
            )
        except Exception as e:
            return None, EvaluationInfrastructureEvent(
                event_id=f"infra-{uuid.uuid4()}",
                execution_id=execution_id,
                event_type=InfrastructureEventType.JUDGE_UNAVAILABLE,
                metadata={"reason": str(e)}
            )
