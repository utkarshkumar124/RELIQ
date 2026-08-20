from fastapi import FastAPI
from app.config import settings

app = FastAPI(
    title="RELIQ API",
    description="AI Agent Reliability Lab Evaluation Engine",
    version="1.0.0"
)

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "reliq-backend",
        "environment": settings.environment
    }

from app.api import agents, evaluations, failures, regression, replay, runs, scenarios

app.include_router(agents.router, prefix="/api/v1")
app.include_router(evaluations.router, prefix="/api/v1")
app.include_router(failures.router, prefix="/api/v1")
app.include_router(regression.router, prefix="/api/v1")
app.include_router(replay.router, prefix="/api/v1")
app.include_router(runs.router, prefix="/api/v1")
app.include_router(scenarios.router, prefix="/api/v1")
