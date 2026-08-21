from fastapi import APIRouter
from typing import List
from datetime import datetime, timedelta
from app.models.execution import Execution, ExecutionStatus

router = APIRouter(prefix="/runs", tags=["runs"])

@router.get("")
@router.get("/", response_model=List[Execution])
def get_runs():
    now = datetime.utcnow()
    return [
        Execution(
            execution_id="exec-001",
            scenario_id="SC-001",
            agent_id="agt-1234",
            agent_version="1.4.2",
            status=ExecutionStatus.COMPLETED,
            start_time=now - timedelta(minutes=5),
            end_time=now - timedelta(minutes=4),
            trace_id="tr-101"
        ),
        Execution(
            execution_id="exec-002",
            scenario_id="SC-002",
            agent_id="agt-1234",
            agent_version="1.4.2",
            status=ExecutionStatus.FAILED,
            start_time=now - timedelta(minutes=10),
            end_time=now - timedelta(minutes=9),
            trace_id="tr-102",
            error_message="Agent refused to process refund without supervisor approval."
        )
    ]
