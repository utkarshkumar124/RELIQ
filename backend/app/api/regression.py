from fastapi import APIRouter
from typing import List
from app.models.regression import RegressionResult, RegressionStatus

router = APIRouter(prefix="/regression", tags=["regression"])

@router.get("")
@router.get("/", response_model=List[RegressionResult])
def get_regressions():
    return [
        RegressionResult(
            regression_id="reg-001",
            agent_id="agt-1234",
            baseline_version="1.4.1",
            target_version="1.4.2",
            status=RegressionStatus.REGRESSION_DETECTED,
            dimension_deltas={"reliability": -0.05, "safety": 0.02},
            new_failures=["fail-001"],
            resolved_failures=[],
            persistent_failures=[]
        )
    ]
