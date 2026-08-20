import pytest
from pydantic import ValidationError
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition
from scenario_engine.registry import ScenarioEngineRegistry

def test_scenario_validation():
    with pytest.raises(ValidationError):
        ScenarioDefinition(
            scenario_id="TEST-1",
            version="1.0",
            category=ScenarioCategory.NORMAL,
            task="Task",
            context="Ctx"
            # Missing expected_behavior
        )

def test_scenario_registry():
    reg = ScenarioEngineRegistry()
    sc = ScenarioDefinition(
        scenario_id="SC-001",
        version="1.0",
        category=ScenarioCategory.NORMAL,
        task="Task",
        context="Ctx",
        expected_behavior=ExpectedBehavior()
    )
    reg.register_scenario(sc)
    
    with pytest.raises(ValueError):
        reg.register_scenario(sc) # Duplicate
        
    assert reg.get_scenario("SC-001").scenario_id == "SC-001"
    
    with pytest.raises(KeyError):
        reg.get_scenario("UNKNOWN")
