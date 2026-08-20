from typing import Dict, Any, Type

class EvaluatorRegistry:
    def __init__(self):
        self._evaluators: Dict[str, Type] = {}

    def register(self, name: str, evaluator_class: Type):
        self._evaluators[name] = evaluator_class

    def get(self, name: str) -> Type:
        if name not in self._evaluators:
            raise KeyError(f"Evaluator '{name}' not found.")
        return self._evaluators[name]

class ScenarioRegistry:
    def __init__(self):
        self._scenarios: Dict[str, Any] = {}

    def register(self, scenario_id: str, scenario_data: Any):
        self._scenarios[scenario_id] = scenario_data

    def get(self, scenario_id: str) -> Any:
        if scenario_id not in self._scenarios:
            raise KeyError(f"Scenario '{scenario_id}' not found.")
        return self._scenarios[scenario_id]

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Any] = {}

    def register(self, tool_name: str, tool_impl: Any):
        self._tools[tool_name] = tool_impl

    def get(self, tool_name: str) -> Any:
        if tool_name not in self._tools:
            raise KeyError(f"Tool '{tool_name}' not found.")
        return self._tools[tool_name]
