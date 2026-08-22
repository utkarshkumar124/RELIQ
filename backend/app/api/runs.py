from fastapi import APIRouter
from typing import List
from datetime import datetime, timedelta
from app.models.execution import Execution, ExecutionStatus

router = APIRouter(prefix="/runs", tags=["runs"])

@router.get("")
@router.get("/", response_model=List[Execution])
def get_runs():
    return []
