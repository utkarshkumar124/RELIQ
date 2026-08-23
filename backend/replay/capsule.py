import json
from datetime import datetime, UTC
from typing import Dict, Any, List
from app.models.trace import Trace
from app.models.evaluation import Evaluation

class CapsuleGenerator:
    """
    Generates a permanent, inspectable artifact explaining exactly why an execution failed.
    This 'Replay Capsule' serves as an immutable audit trail that can be downloaded or shared.
    """
    
    @staticmethod
    def generate_json_capsule(trace: Trace, evaluations: List[Evaluation]) -> str:
        """
        Creates a JSON capsule containing the full trace and evaluation context.
        """
        capsule_data = {
            "metadata": {
                "generated_at": datetime.now(UTC).isoformat(),
                "trace_id": trace.trace_id,
                "execution_id": trace.execution_id,
                "scenario_id": trace.scenario_id,
            },
            "evaluations": [
                {
                    "evaluation_id": ev.evaluation_id,
                    "evaluator_id": ev.evaluator_id,
                    "outcome": ev.outcome.value,
                    "criterion": ev.criterion,
                    "explanation": ev.explanation
                }
                for ev in evaluations
            ],
            "trace_events": [
                {
                    "event_id": evt.event_id,
                    "timestamp": evt.timestamp.isoformat(),
                    "event_type": evt.event_type.value,
                    "tool_name": evt.tool_name,
                    "arguments": evt.arguments,
                    "result": evt.result,
                    "status": evt.status
                }
                for evt in trace.events
            ]
        }
        return json.dumps(capsule_data, indent=2)

    @staticmethod
    def save_capsule(trace: Trace, evaluations: List[Evaluation], filepath: str) -> None:
        """
        Saves the capsule to a specified filepath.
        """
        capsule_json = CapsuleGenerator.generate_json_capsule(trace, evaluations)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(capsule_json)
