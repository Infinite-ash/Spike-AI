import requests

print("=" * 70)
print("TESTING FUSION HALLUCINATION FIX")
print("=" * 70)

query = "What percentage of low-CTR pages also have long title tags?"
print(f"\nQuery: {query}\n")

r = requests.post(
    "http://localhost:8080/query",
    json={"query": query, "propertyId": "516771120"},
    timeout=45
)

data = r.json()
meta = data.get("meta", {})
insights = data.get("insights", "")
partial = data.get("partial", False)

print(f"Intent:  {meta.get('source')}")
print(f"Method:  {meta.get('routing_method')}")
print(f"Partial: {partial}\n")
print(f"Insights Preview:")
print(f"  {insights[:300]}...")

# Validation
if partial and ("cannot" in insights.lower() or "not available" in insights.lower()):
    print("\n✅ PASS - Correctly refused with partial=True")
elif "24" in insights and "low ctr" in insights.lower() and not partial:
    print("\n❌ FAIL - Still hallucinating '24% of low-CTR pages'")
else:
    print(f"\n⚠️  UNKNOWN - Review insights manually")

print("=" * 70)
