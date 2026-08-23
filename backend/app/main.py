from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

app = FastAPI(
    title="RELIQ API",
    description="AI Agent Reliability Lab Evaluation Engine",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "reliq-backend",
        "environment": settings.environment,
        "providers": {
            "groq": bool(settings.groq_api_key),
            "gemini": bool(settings.gemini_api_key),
            "local_lm_studio": settings.lm_studio_base_url,
        }
    }

from app.api import agents, evaluations, failures, regression, replay, runs, scenarios

app.include_router(agents.router, prefix="/api/v1")
app.include_router(evaluations.router, prefix="/api/v1")
app.include_router(failures.router, prefix="/api/v1")
app.include_router(regression.router, prefix="/api/v1")
app.include_router(replay.router, prefix="/api/v1")
app.include_router(runs.router, prefix="/api/v1")
app.include_router(scenarios.router, prefix="/api/v1")

