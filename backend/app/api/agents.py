from fastapi import APIRouter
from typing import List
from app.models.agent import Agent

router = APIRouter(prefix="/agents", tags=["agents"])

@router.get("")
@router.get("/", response_model=List[Agent])
def get_agents():
    return []
