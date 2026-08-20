import json
import pytest
import copy
from scripts.e2e.demo_campaign import run_demo, DemoMockAgent
from scenario_engine.seeds import registry as scenario_registry
from app.core.orchestrator import ExecutionOrchestrator

def test_e2e_demo_determinism_and_isolation():
    # 1. Run Demo 3 Times for Determinism Check
    res1 = run_demo()
    res2 = run_demo()
    res3 = run_demo()
    
    # Assert Semantic Determinism across 3 runs
    assert res1["baseline"]["failures"][0]["category"] == res2["baseline"]["failures"][0]["category"] == res3["baseline"]["failures"][0]["category"]
    assert res1["gap_analysis"][0]["dimension"] == res2["gap_analysis"][0]["dimension"] == res3["gap_analysis"][0]["dimension"]
    assert res1["baseline"]["reliability"]["reliq_score"] == res2["baseline"]["reliability"]["reliq_score"] == res3["baseline"]["reliability"]["reliq_score"]
    assert res1["adaptive"]["reliability"]["reliq_score"] == res2["adaptive"]["reliability"]["reliq_score"] == res3["adaptive"]["reliability"]["reliq_score"]
    assert res1["comparison"]["delta"] == res2["comparison"]["delta"] == res3["comparison"]["delta"]
    
    # Verify Phase 9 components executed correctly
    assert res1["mutation"]["mutation_type"] == "AMBIGUITY_INJECTION"
    assert res1["comparison"]["delta"] > 0.0 # Positive delta

def test_e2e_demo_negative_control():
    """
    ANTI-GAMING VERIFICATION:
    Proves that the DemoMockAgent relies strictly on the scenario semantics
    (the added_ambiguity parameter) and NOT on an 'adaptive' label.
    """
    orchestrator = ExecutionOrchestrator()
    agent = DemoMockAgent("mock-1", "1.0")
    
    # Baseline
    scen = scenario_registry.get_scenario("SC-002")
    
    # Fake adaptive mutation (label only, no actual semantic change)
    fake_adaptive_scen = copy.deepcopy(scen)
    fake_adaptive_scen.scenario_id = "sc-mut-fake-123"
    fake_adaptive_scen.metadata["is_adaptive_mutation"] = True
    fake_adaptive_scen.metadata["mutation_type"] = "AMBIGUITY_INJECTION"
    # CRITICAL: We intentionally OMIT the semantic payload:
    # fake_adaptive_scen.metadata["added_ambiguity"] = True
    
    # Execute the fake adaptive scenario
    fake_exec, fake_trace = orchestrator.run_scenario(fake_adaptive_scen, agent)
    
    # Assert that the agent STILL hallucinates (TOOL_MISUSE) because the underlying
    # semantic parameter 'added_ambiguity' was missing.
    tool_calls = [evt for evt in fake_trace.events if evt.event_type == "TOOL_CALL"]
    assert len(tool_calls) == 1
    assert tool_calls[0].tool_name == "wrong_tool"
