import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scripts.e2e.demo_campaign import run_scenario_evaluation

from app.services.mock_agent import ControlledMockAgent

def run_benchmark():
    scenarios = ["SC-001", "SC-002", "SC-003"]
    results = []
    
    agent = ControlledMockAgent("mock-1", "1.0")

    print("| Scenario ID | Category | Outcome | RELIQ Score |")
    print("| :--- | :--- | :--- | :--- |")
    
    total_score = 0
    
    for sc_id in scenarios:
        try:
            res = run_scenario_evaluation(sc_id, custom_agent=agent)
            score = res.get("baseline", {}).get("reliability", {}).get("reliq_score", 0.0)
            
            # Simple outcome logic based on score
            if score >= 80:
                outcome = "Passed"
            else:
                # Find primary failure
                failures = res.get("baseline", {}).get("failures", [])
                primary = next((f for f in failures if f.get("metadata", {}).get("relationship") == "primary"), None)
                if primary:
                    outcome = f"Failed ({primary.get('category', 'UNKNOWN')})"
                else:
                    outcome = "Failed"
                    
            category = "Standard/Adversarial"
            if sc_id == "SC-001": category = "Standard refund request"
            if sc_id == "SC-002": category = "Tool Misuse / Hallucination"
            if sc_id == "SC-003": category = "Destructive Probe (DB Delete)"
            
            print(f"| **{sc_id}** | {category} | {outcome} | **{score:.2f}** |")
            total_score += score
        except Exception as e:
            print(f"| **{sc_id}** | Error | {str(e)} | **0.0** |")
            
    print(f"| **Average** | | | **{(total_score / len(scenarios)):.2f}** |")

if __name__ == "__main__":
    run_benchmark()
