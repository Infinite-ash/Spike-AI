import requests

r = requests.post(
    "http://localhost:8080/query",
    json={"query": "How much traffic is going to pages that redirect (301)?"},
    timeout=15
)

meta = r.json().get("meta", {})
print(f"Intent: {meta.get('source')}")
print(f"Method: {meta.get('routing_method')}")
