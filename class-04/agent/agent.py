"""A bounded tool calling agent over a workload status snapshot."""
import json
import os
import urllib.request

with open("/snapshot/deployments.json") as file:
    workloads = json.load(file)

tools = [
    {"type": "function", "function": {
        "name": "list_workloads", "description": "List workload names and replica counts.",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {
        "name": "get_workload", "description": "Get recorded status for one workload.",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string"}}, "required": ["name"]}}},
]


def execute(name, arguments):
    if name == "list_workloads":
        return [{k: w[k] for k in ("name", "desired", "ready")} for w in workloads]
    if name == "get_workload":
        return next((w for w in workloads if w["name"] == arguments.get("name")),
                    {"error": "Workload not found"})
    return {"error": "Unknown tool"}


messages = [
    {"role": "system", "content": "Use the provided tools to inspect recorded workload status. "
     "Report evidence and suggest human follow up. Do not claim to have changed anything."},
    {"role": "user", "content": os.environ["QUESTION"]},
]
for _ in range(6):
    payload = json.dumps({"model": os.environ["MODEL"], "messages": messages,
                          "tools": tools, "stream": False}).encode()
    request = urllib.request.Request("http://ollama:11434/api/chat", data=payload,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        message = json.load(response)["message"]
    messages.append(message)
    calls = message.get("tool_calls", [])
    if not calls:
        print(message.get("content", ""), flush=True)
        break
    for call in calls:
        function = call["function"]
        name = function["name"]
        arguments = function.get("arguments", {})
        print(json.dumps({"tool": name, "arguments": arguments}), flush=True)
        result = execute(name, arguments)
        messages.append({"role": "tool", "tool_name": name, "content": json.dumps(result)})
else:
    raise RuntimeError("Agent reached the maximum number of turns")
