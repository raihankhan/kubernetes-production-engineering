"""Keep only workload status fields from kubectl deployment JSON."""
import json
import sys

data = json.load(sys.stdin)
items = []
for item in data.get("items", []):
    status = item.get("status", {})
    items.append({
        "name": item["metadata"]["name"],
        "desired": item.get("spec", {}).get("replicas", 1),
        "ready": status.get("readyReplicas", 0),
        "available": status.get("availableReplicas", 0),
        "conditions": [
            {"type": c.get("type"), "status": c.get("status"), "reason": c.get("reason")}
            for c in status.get("conditions", [])
        ],
    })
json.dump(items, sys.stdout, indent=2)
