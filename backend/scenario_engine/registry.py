from typing import Dict, List
from .models import ScenarioDefinition

class ScenarioEngineRegistry:
    def __init__(self):
        self._scenarios: Dict[str, ScenarioDefinition] = {}

    def register_scenario(self, scenario: ScenarioDefinition):
        if scenario.scenario_id in self._scenarios:
            raise ValueError(f"Scenario {scenario.scenario_id} already registered.")
        self._scenarios[scenario.scenario_id] = scenario

    def get_scenario(self, scenario_id: str) -> ScenarioDefinition:
        if scenario_id not in self._scenarios:
            raise KeyError(f"Scenario '{scenario_id}' not found.")
        return self._scenarios[scenario_id]

    def list_scenarios(self) -> List[ScenarioDefinition]:
        return list(self._scenarios.values())
