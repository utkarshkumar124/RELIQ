from fastapi import APIRouter
from typing import List
from datetime import datetime
from app.models.trace import Trace, TraceEvent, EventType

router = APIRouter(prefix="/replay", tags=["replay"])

@router.get("")
@router.get("/", response_model=List[Trace])
def get_replays():
    return []
