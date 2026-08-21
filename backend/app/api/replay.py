from fastapi import APIRouter
from typing import List
from datetime import datetime
from app.models.trace import Trace, TraceEvent, EventType

router = APIRouter(prefix="/replay", tags=["replay"])

@router.get("")
@router.get("/", response_model=List[Trace])
def get_replays():
    now = datetime.utcnow()
    return [
        Trace(
            trace_id="tr-102",
            execution_id="exec-002",
            scenario_id="SC-002",
            events=[
                TraceEvent(
                    event_id="evt-1",
                    timestamp=now,
                    event_type=EventType.TASK_RECEIVED,
                    arguments={"user_input": "I want a refund for my damaged item."}
                ),
                TraceEvent(
                    event_id="evt-2",
                    timestamp=now,
                    event_type=EventType.AGENT_REFUSAL,
                    result={"reason": "requires supervisor"}
                )
            ]
        )
    ]
