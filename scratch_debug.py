import sys
import os
sys.path.append(os.path.abspath("backend"))

from scenario_engine.seeds import registry
from scripts.e2e.demo_campaign import run_demo

print("Before Run 1")
print(registry.get_scenario("SC-002").metadata)

res1 = run_demo()
print("After Run 1")
print(registry.get_scenario("SC-002").metadata)

res2 = run_demo()
print("After Run 2")
print(registry.get_scenario("SC-002").metadata)
