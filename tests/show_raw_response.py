"""
Show Raw API Response
======================
This script shows the EXACT JSON response from the API endpoint.
"""

import requests
import json

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

# Test Query
query = "Group all pages by indexability status and provide a count for each group"

print("=" * 80)
print("RAW API RESPONSE EXAMPLE")
print("=" * 80)
print(f"\nQuery: {query}\n")

payload = {"query": query, "propertyId": PROPERTY_ID}

try:
    r = requests.post(BASE_URL, json=payload, timeout=120)
    
    if r.status_code == 200:
        print(f"Status Code: {r.status_code}\n")
        print("=" * 80)
        print("FULL JSON RESPONSE:")
        print("=" * 80)
        
        # Pretty print the JSON
        response_json = r.json()
        print(json.dumps(response_json, indent=2))
        
        print("\n" + "=" * 80)
        print("KEY FIELDS CHECK:")
        print("=" * 80)
        print(f"✓ meta.source: {response_json.get('meta', {}).get('source')}")
        print(f"✓ rows (count): {len(response_json.get('rows', []))}")
        print(f"✓ insights (length): {len(response_json.get('insights', ''))} chars")
        print(f"✓ partial: {response_json.get('partial')}")
        print(f"✓ errors: {response_json.get('errors')}")
        
    else:
        print(f"Error: HTTP {r.status_code}")
        print(r.text)
        
except Exception as e:
    print(f"Exception: {e}")
