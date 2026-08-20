import sys
import os
import json
sys.path.append(os.path.abspath("backend"))

from scripts.e2e.demo_campaign import run_demo

res = run_demo()

print(json.dumps(res, indent=2))
