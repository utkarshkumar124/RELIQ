from fastapi import APIRouter
from typing import List
from app.models.agent import Agent

router = APIRouter(prefix="/agents", tags=["agents"])

@router.get("")
@router.get("/", response_model=List[Agent])
def get_agents():
    return [
        Agent(
            agent_id="agt-1234",
            name="Refund Concierge",
            version="1.4.2",
            agent_type="SupportBot"
        )
    ]
