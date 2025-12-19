import requests
import json

print("=" * 70)
print("TESTING: ROBUST ROUTING & ERROR MESSAGING")
print("=" * 70)

test_cases = [
    {
        "id": 1,
        "query": "Are pages with duplicate title tags performing worse than unique ones?",
        "expected_intent": "fusion",  # "performing" should trigger GA4
        "test": "routing_fix"
    },
    {
        "id": 2,
        "query": "What percentage of low-CTR pages have long title tags?",
        "expected_error_keyword": "CTR is a Google Search Console metric",
        "test": "contextual_error"
    }
]

for tc in test_cases:
    print(f"\n[Test {tc['id']}] {tc['query'][:60]}...")
    
    try:
        r = requests.post(
            "http://localhost:8080/query",
            json={"query": tc['query'], "propertyId": "516771120"},
            timeout=30
        )
        
        meta = r.json().get("meta", {})
        summary = r.json().get("insights", "")
        
        intent = meta.get("source", "")
        
        if tc.get("test") == "routing_fix":
            # Check if "performing" triggers fusion
            if "fusion" in intent:
                print(f"  ✅ PASS - Routed to {intent} (Correct)")
            else:
                print(f"  ❌ FAIL - Routed to {intent} (Expected fusion)")
        
        elif tc.get("test") == "contextual_error":
            # Check if error message is helpful
            expected_keyword = tc.get("expected_error_keyword", "")
            if expected_keyword.lower() in summary.lower():
                print(f"  ✅ PASS - Contextual error: '{expected_keyword[:40]}...'")
            else:
                print(f"  ❌ FAIL - Generic error (missing context)")
                print(f"     Got: {summary[:100]}...")
    
    except Exception as e:
        print(f"  ❌ ERROR: {e}")

print("\n" + "=" * 70)
