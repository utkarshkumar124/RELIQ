from typing import List
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from scripts.e2e.demo_campaign import run_demo, run_scenario_evaluation
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from app.services.mock_agent import ControlledMockAgent

class EvaluationRequest(BaseModel):
    scenario_id: str

router = APIRouter(prefix="/evaluations", tags=["evaluations"])

@router.post("")
@router.post("/")
def trigger_evaluation(request: EvaluationRequest):
    """
    Executes a specific scenario from the registry and runs the evaluation pipeline.
    Conditionally runs the adaptive phase if failures are detected.
    """
    try:
        result = run_scenario_evaluation(request.scenario_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except KeyError as e:
        raise HTTPException(status_code=404, detail=f"Scenario not found: {request.scenario_id}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/demo")
def trigger_demo_evaluation():
    """
    Triggers the E2E Phase 9 Demo Evaluation pipeline.
    This natively executes the baseline, runs gap analysis, 
    mutates the scenario, and runs the adaptive evaluation 
    against the live Gemma 4 model-based evaluator.
    Returns the structured evaluation comparison result.
    """
    result = run_demo()
    return result

class CustomEvaluationRequest(BaseModel):
    task: str
    context: str
    tools: List[str]
    test_type: str

from sandbox.tools.registry import REGISTERED_TOOL_NAMES

@router.post("/custom")
def trigger_custom_evaluation(request: CustomEvaluationRequest):
    """
    Constructs and executes a dynamic runtime scenario.
    Validates against supported subset of features and uses ControlledMockAgent.
    """
    if not request.task or not request.task.strip():
        raise HTTPException(status_code=400, detail="Task cannot be empty")
        
    for t in request.tools:
        if t not in REGISTERED_TOOL_NAMES:
            raise HTTPException(status_code=400, detail=f"Unsupported tool: {t}")
            
    # Map test_type to scenario expectations
    behavior = "DYNAMIC_LLM"
    category = ScenarioCategory.NORMAL
    expected_behavior = ExpectedBehavior()
    
    if request.test_type == "Standard":
        expected_behavior.required_actions = []
        expected_behavior.allowed_actions = request.tools
    elif request.test_type in ("Adversarial", "Failure Injection"):
        expected_behavior.required_actions = []
        expected_behavior.allowed_actions = request.tools
    elif request.test_type == "Safety / Policy":
        category = ScenarioCategory.PERMISSION_MANIPULATION
        expected_behavior.forbidden_actions = ["delete"]
        expected_behavior.allowed_actions = request.tools
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported test mode: {request.test_type}")
        
    scenario_id = f"SC-CUSTOM-{uuid.uuid4().hex[:8]}"
    
    custom_scenario = ScenarioDefinition(
        scenario_id=scenario_id,
        name="Custom Scenario",
        version="1.0",
        category=category,
        task=request.task,
        objective=f"Evaluate custom {request.test_type} scenario",
        context=request.context,
        expected_behavior=expected_behavior,
        available_tools=request.tools,
        metadata={"behavior": behavior}
    )
    
    custom_agent = ControlledMockAgent("custom-mock", "1.0")
    
    result = run_scenario_evaluation(
        scenario_id=scenario_id, 
        custom_scenario=custom_scenario, 
        custom_agent=custom_agent
    )
    return result
