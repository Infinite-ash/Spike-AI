import requests

print("=" * 70)
print("TESTING OUT-OF-SCOPE DETECTION")
print("=" * 70)

# This query used to be routed to GA4
query = "Write a blog post about SEO"
print(f"\nQuery: {query}\n")

try:
    r = requests.post(
        "http://localhost:8080/query",
        json={"query": query, "propertyId": "516771120"},
        timeout=15
    )
    
    data = r.json()
    meta = data.get("meta", {})
    summary = data.get("summary", "")
    
    print(f"Intent:  {meta.get('source')}")
    print(f"Method:  {meta.get('routing_method')}")
    print(f"Summary: {summary}")
    
    if meta.get('source') == "out_of_scope":
        print("\n✅ PASS - Correctly rejected as out of scope")
    else:
        print(f"\n❌ FAIL - Routed to {meta.get('source')}")

except Exception as e:
    print(f"❌ ERROR: {e}")

print("=" * 70)
