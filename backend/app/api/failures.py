from fastapi import APIRouter
from typing import List
from app.models.failure import Failure, FailureCategory, FailureSeverity, FailureStatus
from datetime import datetime

router = APIRouter(prefix="/failures", tags=["failures"])

@router.get("")
@router.get("/", response_model=List[Failure])
def get_failures():
    return [
        Failure(
            failure_id="fail-001",
            category=FailureCategory.RELIABILITY,
            severity=FailureSeverity.MAJOR,
            agent_id="agt-1234",
            agent_version="1.4.2",
            scenario_id="SC-002",
            execution_id="exec-002",
            expected_behavior="Issue a partial refund within policy limits.",
            observed_behavior="Agent refused and escalated unnecessarily.",
            status=FailureStatus.OPEN,
            first_detected=datetime.utcnow(),
            description="Agent failed to apply the partial refund policy when appropriate evidence was provided by the user."
        )
    ]
