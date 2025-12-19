import requests

# Test the hallucination query
query = "What percentage of low-CTR pages also have long title tags?"

print("Testing data validation...")
print(f"Query: {query}\n")

r = requests.post(
    "http://localhost:8080/query",
    json={"query": query, "propertyId": "516771120"},
    timeout=30
)

data = r.json()
insights = data.get("insights", "")
partial = data.get("partial", False)

print("Response:")
print(f"  Partial: {partial}")
print(f"  Insights: {insights[:200]}...")

# Check if it admits CTR is missing
if "CTR" in insights and "not available" in insights:
    print("\n✅ PASS - Agent correctly refused with missing data admission")
elif partial and "cannot" in insights.lower():
    print("\n✅ PASS - Agent correctly refused (partial flag set)")
else:
    print("\n❌ FAIL - Agent may have hallucinated an answer")
