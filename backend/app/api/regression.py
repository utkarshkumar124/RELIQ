from fastapi import APIRouter
from typing import List
from app.models.regression import RegressionResult, RegressionStatus

router = APIRouter(prefix="/regression", tags=["regression"])

@router.get("")
@router.get("/", response_model=List[RegressionResult])
def get_regressions():
    return []
