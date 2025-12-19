"""Debug Q3 specifically"""
import requests
import json

query = "Calculate the percentage of indexable pages on the site"

r = requests.post("http://localhost:8080/query", json={"query": query, "propertyId": "516771120"}, timeout=120)

print("Status:", r.status_code)
print("\nResponse:")
print(json.dumps(r.json(), indent=2))
