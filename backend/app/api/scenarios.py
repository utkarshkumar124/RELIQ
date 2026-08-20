from fastapi import APIRouter
from scenario_engine.seeds import registry

router = APIRouter(prefix="/scenarios", tags=["scenarios"])

@router.get("")
@router.get("/")
def get_scenarios():
    """
    Returns all registered scenarios.
    """
    scenarios = registry.list_scenarios()
    return scenarios
