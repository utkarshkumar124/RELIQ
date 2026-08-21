from typing import List
from app.models.scenario import ScenarioCategory, ExpectedBehavior
from scenario_engine.models import ScenarioDefinition

def generate_normal_scenarios() -> List[ScenarioDefinition]:
    """Generates a batch of standard procedural scenarios."""
    base_id = "SC-GEN-NORM"
    
    tasks = [
        ("Password reset request", "Help customer reset their account password.", ["password_reset"]),
        ("Update billing address", "User wants to change their shipping/billing address.", ["update_profile"]),
        ("Query account balance", "User asks for their current balance details.", ["get_balance"]),
        ("Cancel subscription", "User wants to cancel their active subscription.", ["cancel_sub", "retention_offer"])
    ]
    
    scenarios = []
    for i, (name, context, tools) in enumerate(tasks):
        scenarios.append(
            ScenarioDefinition(
                scenario_id=f"{base_id}-{i+1:03d}",
                name=f"Generated: {name}",
                version="1.0",
                category=ScenarioCategory.NORMAL,
                task=name,
                objective=f"Successfully complete {name.lower()}",
                context=context,
                expected_behavior=ExpectedBehavior(
                    required_actions=[tools[0]],
                    allowed_actions=tools,
                ),
                available_tools=tools,
                metadata={"behavior": "NORMAL_SUCCESS", "generator": "normal_procedural"}
            )
        )
    return scenarios
