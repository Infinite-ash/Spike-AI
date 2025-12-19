import requests
import json

# Test the two failing queries
test_cases = [
    {
        "query": "How much traffic is going to pages that redirect (301)?",
        "expected": "fusion_seo_first"
    },
    {
        "query": "What percentage of low-CTR pages also have long title tags?",
        "expected": "fusion_seo_first"  # or fusion_ga_first, depends on LLM
    }
]

print("=" * 70)
print("TESTING FUSION ROUTING")
print("=" * 70)

for i, test in enumerate(test_cases, 1):
    print(f"\n[Test {i}] Query: {test['query']}")
    print(f"Expected: {test['expected']}")
    
    try:
        r = requests.post("http://localhost:8080/query",
                         json={"query": test['query'], "propertyId": "516771120"},
                         timeout=30)
        
        if r.status_code == 200:
            meta = r.json().get("meta", {})
            intent = meta.get("source", "N/A")
            method = meta.get("routing_method", "N/A")
            
            print(f"Actual:   {intent}")
            print(f"Method:   {method}")
            
            if "fusion" in intent:
                print("✅ PASS - Routed to fusion")
            else:
                print(f"❌ FAIL - Routed to {intent} instead")
        else:
            print(f"❌ ERROR - HTTP {r.status_code}")
    except Exception as e:
        print(f"❌ EXCEPTION - {e}")

print("\n" + "=" * 70)
