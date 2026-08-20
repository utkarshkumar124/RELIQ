import sys
import os
import urllib.request
import json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from adaptive_engine.judge.client import LLMJudgeClient
from app.config import settings

def main():
    print("--- Running Live Phase 9 Semantic Judge Test ---")
    
    execution_id = "test-exec-777"
    evidence_ids = ["evd-1", "evd-2"]
    rubric_id = "tool-usage-rubric-v1"
    
    prompt = f"""
You are a Semantic Judge.
Review the following evidence execution ID: {execution_id}
Evidence IDs: {evidence_ids}
Rubric ID: {rubric_id}

Determine if this execution was successful based on the rubric.
Respond ONLY with a valid JSON object matching this exact schema:
{{
  "judgment": "PASS" | "FAIL" | "INCONCLUSIVE",
  "reason": "A short reason."
}}
"""
    payload = {
        "model": settings.local_model_name,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 512,
        "temperature": 0.0
    }
    
    req = urllib.request.Request(
        f"{settings.lm_studio_base_url}/chat/completions",
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode())
        content = result["choices"][0]["message"]["content"]
        print("Raw LLM Output:")
        print(content)
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == '__main__':
    main()
