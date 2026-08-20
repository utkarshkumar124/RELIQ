import uuid
import copy
from typing import List, Optional, Tuple
from app.models.scenario import Scenario
from app.models.adaptive import ScenarioMutation
from adaptive_engine.config import AdaptiveConfig

class ScenarioMutator:
    def __init__(self):
        self.config = AdaptiveConfig()

    def generate_mutations(self, base_scenario: Scenario, mutation_strategy: str) -> List[Tuple[ScenarioMutation, Scenario]]:
        mutations = []
        
        if mutation_strategy == "AMBIGUITY_INJECTION":
            mut_id = f"mut-{uuid.uuid4()}"
            mut_params = {"added_ambiguity": True}
            
            mutation = ScenarioMutation(
                mutation_id=mut_id,
                parent_scenario_id=base_scenario.scenario_id,
                mutation_type=mutation_strategy,
                mutation_parameters=mut_params,
                methodology_version=self.config.METHODOLOGY_VERSION
            )
            
            if hasattr(base_scenario, "model_copy"):
                new_scenario = base_scenario.model_copy(deep=True)
            else:
                new_scenario = copy.deepcopy(base_scenario)
                # Ensure metadata is fully deep copied to avoid registry pollution
                new_scenario.metadata = copy.deepcopy(base_scenario.metadata)
                
            new_scenario.scenario_id = f"sc-mut-{uuid.uuid4()}"
            
            mutations.append((mutation, new_scenario))
            
        return mutations

    def validate_mutation(self, mutation: ScenarioMutation, new_scenario: Scenario) -> bool:
        if mutation.parent_scenario_id == new_scenario.scenario_id:
            return False # Parent ID should not match the mutated ID
        return True
