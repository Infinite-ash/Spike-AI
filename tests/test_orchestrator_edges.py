"""
Orchestrator Edge Case Test Suite
==================================
Tests the 15 hardest routing scenarios from Gemini + GPT recommendations.
"""
import requests
import json

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

# 15 Hard Edge Cases
EDGE_CASES = [
    # Fusion Cases (Most Complex)
    {
        "id": 1,
        "query": "Which pages with missing canonical tags are receiving the highest organic traffic?",
        "expected_intent": "fusion",
        "reason": "Canonicals (SEO) + Traffic (GA4)"
    },
    {
        "id": 2,
        "query": "How much traffic is going to pages that redirect (301)?",
        "expected_intent": "fusion",
        "reason": "Redirects (SEO) + Traffic quantification (GA4)"
    },
    {
        "id": 3,
        "query": "What percentage of low-CTR pages also have long title tags?",
        "expected_intent": "fusion",
        "reason": "CTR (GA4) + Title length (SEO)"
    },
    {
        "id": 4,
        "query": "List pages with high bounce rate AND missing meta descriptions",
        "expected_intent": "fusion",
        "reason": "Bounce rate (GA4) + Meta (SEO)"
    },
    {
        "id": 5,
        "query": "What SEO problems exist on the top 10 landing pages by traffic?",
        "expected_intent": "fusion",
        "reason": "Top pages (GA4) + SEO audit"
    },
    
    # Pure SEO Cases
    {
        "id": 6,
        "query": "Which pages are returning a 404 error?",
        "expected_intent": "seo",
        "reason": "Status code check"
    },
    {
        "id": 7,
        "query": "List all pages with title tags longer than 60 characters",
        "expected_intent": "seo",
        "reason": "HTML attribute check"
    },
    {
        "id": 8,
        "query": "Do any pages have duplicate H1 tags?",
        "expected_intent": "seo",
        "reason": "Content audit"
    },
    {
        "id": 9,
        "query": "Find pages that are 301 redirects",
        "expected_intent": "seo",
        "reason": "Server response check"
    },
    {
        "id": 10,
        "query": "Show me all pages that are non-indexable",
        "expected_intent": "seo",
        "reason": "Robots directive check"
    },
    
    # Pure GA4 Cases
    {
        "id": 11,
        "query": "How many people visited the site yesterday?",
        "expected_intent": "ga4",
        "reason": "User count + time range"
    },
    {
        "id": 12,
        "query": "What is my most popular page by views this month?",
        "expected_intent": "ga4",
        "reason": "Pageview ranking"
    },
    {
        "id": 13,
        "query": "Are more users coming from Mobile or Desktop?",
        "expected_intent": "ga4",
        "reason": "Device category"
    },
    {
        "id": 14,
        "query": "What is the bounce rate for visitors from India?",
        "expected_intent": "ga4",
        "reason": "Metric + geo dimension"
    },
    {
        "id": 15,
        "query": "Did traffic spike after we launched the campaign?",
        "expected_intent": "ga4",
        "reason": "Trend analysis"
    }
]

def test_edge_cases():
    print("=" * 80)
    print("ORCHESTRATOR EDGE CASE TEST SUITE")
    print("=" * 80)
    print(f"Testing {len(EDGE_CASES)} scenarios...\n")
    
    results = {"passed": 0, "failed": 0, "errors": 0}
    failures = []
    
    for case in EDGE_CASES:
        case_id = case["id"]
        query = case["query"]
        expected = case["expected_intent"]
        
        print(f"[{case_id}/15] Testing: {query[:60]}...")
        
        try:
            payload = {"query": query, "propertyId": PROPERTY_ID}
            r = requests.post(BASE_URL, json=payload, timeout=30)
            
            if r.status_code == 200:
                data = r.json()
                actual_intent = data.get("meta", {}).get("source", "unknown")
                routing_method = data.get("meta", {}).get("routing_method", "unknown")
                
                if actual_intent == expected:
                    print(f"  [PASS] Routed to: {actual_intent} (method: {routing_method})")
                    results["passed"] += 1
                else:
                    print(f"  [FAIL] Expected: {expected}, Got: {actual_intent} (method: {routing_method})")
                    results["failed"] += 1
                    failures.append({
                        "id": case_id,
                        "query": query,
                        "expected": expected,
                        "actual": actual_intent,
                        "method": routing_method
                    })
            else:
                print(f"  [ERROR] HTTP {r.status_code}")
                results["errors"] += 1
                
        except Exception as e:
            print(f"  [EXCEPTION] {str(e)[:50]}")
            results["errors"] += 1
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Passed:  {results['passed']}/{len(EDGE_CASES)}")
    print(f"Failed:  {results['failed']}/{len(EDGE_CASES)}")
    print(f"Errors:  {results['errors']}/{len(EDGE_CASES)}")
    print(f"Accuracy: {results['passed'] / len(EDGE_CASES) * 100:.1f}%")
    
    if failures:
        print("\n" + "-" * 80)
        print("FAILED CASES:")
        print("-" * 80)
        for f in failures:
            print(f"[{f['id']}] Expected: {f['expected']}, Got: {f['actual']} ({f['method']})")
            print(f"    Query: {f['query']}")
    
    print("=" * 80)

if __name__ == "__main__":
    test_edge_cases()
