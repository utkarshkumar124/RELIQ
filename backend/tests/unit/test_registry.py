import pytest
from app.core.registry import EvaluatorRegistry, ScenarioRegistry, ToolRegistry

def test_evaluator_registry():
    registry = EvaluatorRegistry()
    
    class DummyEvaluator:
        pass
        
    registry.register("dummy", DummyEvaluator)
    
    cls = registry.get("dummy")
    assert cls is DummyEvaluator
    
    with pytest.raises(KeyError):
        registry.get("nonexistent")

def test_scenario_registry():
    registry = ScenarioRegistry()
    registry.register("scen-1", {"data": "test"})
    assert registry.get("scen-1") == {"data": "test"}

def test_tool_registry():
    registry = ToolRegistry()
    registry.register("search", lambda x: x)
    func = registry.get("search")
    assert func("test") == "test"
