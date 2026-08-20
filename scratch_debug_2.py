import sys
import os
sys.path.append(os.path.abspath("backend"))

from scenario_engine.seeds import registry
from scripts.e2e.demo_campaign import DemoMockAgent
from app.core.orchestrator import ExecutionOrchestrator
from scripts.e2e.demo_campaign import run_demo

print("Before Run 1")
s = registry.get_scenario("SC-002")
print("Registry metadata:", s.metadata)

agent = DemoMockAgent("mock-1", "1.0")
orchestrator = ExecutionOrchestrator()
exec, trace = orchestrator.run_scenario(s, agent)
print("Manual Trace events:")
for e in trace.events:
    print(e.event_type, getattr(e, 'tool_name', None))

print("\nStarting run_demo()...")
res1 = run_demo()
print("After Run 1")
