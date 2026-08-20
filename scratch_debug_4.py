import sys
import os
sys.path.append(os.path.abspath("backend"))

from scripts.e2e.demo_campaign import run_demo

res = run_demo()

print([t['event_type'] + ' ' + str(t.get('tool_name')) for t in res['baseline']['trace']['events']])
