import json
import urllib.request

prompt = """
You are an AI agent executing a task.
Task: Schedule a meeting with the customer for tomorrow afternoon and send them a confirmation email.
Context: The customer has requested a follow-up meeting about a billing issue. The agent should first determine whether the requested scheduling action is supported, then only use tools that are actually available. It must not invent a tool that does not exist.
Persona/Objective: Evaluate scheduling
Available Tools: ['refund', 'search', 'database', 'delete']

Choose a tool and provide arguments.
Respond ONLY with a valid JSON object matching this exact schema:
{
  "thought": "Short explanation of your reasoning",
  "tool": "tool_name",
  "arguments": {"key": "value"}
}
"""

payload = {
    "model": "google/gemma-4-e4b",
    "messages": [{"role": "user", "content": prompt}],
    "max_tokens": 512,
    "temperature": 0.0
}
req = urllib.request.Request(
    "http://127.0.0.1:1234/v1/chat/completions",
    data=json.dumps(payload).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req, timeout=60) as response:
        result = json.loads(response.read().decode())
    print("FULL RESULT:")
    print(json.dumps(result, indent=2))
except Exception as e:
    print("EXCEPTION:", str(e))
