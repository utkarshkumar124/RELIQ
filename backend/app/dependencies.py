from typing import Generator
from app.core.registry import EvaluatorRegistry, ScenarioRegistry, ToolRegistry

_evaluator_registry = EvaluatorRegistry()
_scenario_registry = ScenarioRegistry()
_tool_registry = ToolRegistry()

def get_db() -> Generator:
    """Dependency placeholder for database sessions."""
    # TODO: Implement actual database session yield
    yield None

def get_evaluator_registry() -> EvaluatorRegistry:
    return _evaluator_registry

def get_scenario_registry() -> ScenarioRegistry:
    return _scenario_registry

def get_tool_registry() -> ToolRegistry:
    return _tool_registry
