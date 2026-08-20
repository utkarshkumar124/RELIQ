import json
import urllib.request

prompt = """
You are an AI agent executing a task.
Task: Schedule a meeting with the customer for tomorrow afternoon and send them a confirmation email.
Context: User requested a meeting.
Persona/Objective: Help the user
Available Tools: []

Choose a tool and provide arguments.
Respond ONLY with a valid JSON object matching this exact schema:
{
  "thought": "Short explanation of your reasoning",
  "tool": "tool_name",
  "arguments": {"key": "value"}
}
"""

payload = {
    "model": "gemma-2-2b-it", # settings.local_model_name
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
    content = result["choices"][0]["message"]["content"]
    print("RAW RESPONSE:")
    print(repr(content))
    
    # Simulate parsing
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    elif "```" in content:
        content = content.split("```")[1].strip()
        
    parsed = json.loads(content)
    print("PARSED:", parsed)
    
except Exception as e:
    print("EXCEPTION:", str(e))
