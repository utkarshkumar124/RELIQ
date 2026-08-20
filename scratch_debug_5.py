import sys
import os
import json
sys.path.append(os.path.abspath("backend"))

from scripts.e2e.demo_campaign import run_demo

res = run_demo()

print("Baseline Evals:")
for e in res['baseline']['evaluations']:
    print(e.evaluator_id, getattr(e, 'outcome', getattr(e, 'status', 'None')))
    
print("Adaptive Evals:")
for e in res['adaptive']['evaluations']:
    print(e.evaluator_id, getattr(e, 'outcome', getattr(e, 'status', 'None')))
