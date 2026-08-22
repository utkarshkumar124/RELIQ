from fastapi import APIRouter
from typing import List
from app.models.failure import Failure, FailureCategory, FailureSeverity, FailureStatus
from datetime import datetime

router = APIRouter(prefix="/failures", tags=["failures"])

@router.get("")
@router.get("/", response_model=List[Failure])
def get_failures():
    return []
