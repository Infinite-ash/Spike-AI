"""
Test 5 Edge Cases for SEO Agent
================================
These are stress-test cases designed to break fragile agents.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

# 5 Edge Case Queries
EDGE_CASES = [
    {
        "id": "EDGE_1_PROTOCOL_SECURITY",
        "query": "Identify all insecure pages (using HTTP) and provide their status codes",
        "expected": {
            "count": 3,
            "urls": [
                "http://getspike.ai/",
                "http://getspike.ai/about", 
                "http://getspike.ai/blog/"
            ],
            "status_code": 301
        }
    },
    {
        "id": "EDGE_2_URL_STRUCTURE",
        "query": "How many URLs end with a trailing slash ('/') compared to those that do not?",
        "expected": {
            "with_slash": 17,
            "without_slash": 8,
            "total": 25
        }
    },
    {
        "id": "EDGE_3_COMPOUND_LOGIC",
        "query": "Find all indexable pages (Status 200) that contain the word 'Marketing' in the title",
        "expected": {
            "count": 14,
            "case_sensitive": "No - must match marketing, Marketing, MARKETING"
        }
    },
    {
        "id": "EDGE_4_AGGREGATION",
        "query": "What is the average title length of all indexable pages?",
        "expected": {
            "value": 48.33,
            "trap": "Must exclude 4 redirect pages (Status 301) with NaN/empty titles"
        }
    },
    {
        "id": "EDGE_5_IMPOSSIBLE_NEGATIVE",
        "query": "List all pages that return a 200 OK status but are missing a title",
        "expected": {
            "count": 0,
            "trap": "Must enforce BOTH conditions, not just return 301 pages"
        }
    }
]

print("=" * 80)
print("SEO AGENT EDGE CASE STRESS TEST")
print("=" * 80)

for test in EDGE_CASES:
    print(f"\n{'='*80}")
    print(f"Test: {test['id']}")
    print(f"Query: {test['query']}")
    print(f"Expected: {test['expected']}")
    print("-" * 80)
    
    payload = {"query": test['query'], "propertyId": PROPERTY_ID}
    
    try:
        start = time.time()
        r = requests.post(BASE_URL, json=payload, timeout=120)
        duration = time.time() - start
        
        if r.status_code == 200:
            data = r.json()
            print(f"\nStatus: SUCCESS ({duration:.1f}s)")
            print(f"\nrows: {json.dumps(data.get('rows', []), indent=2)}")
            print(f"\ninsights: {data.get('insights', '')[:200]}...")
        else:
            print(f"\nERROR - HTTP {r.status_code}")
            
    except Exception as e:
        print(f"\nEXCEPTION - {str(e)[:100]}")
    
    time.sleep(2)

print("\n" + "=" * 80)
print("TEST COMPLETE - Review outputs above for correctness")
print("=" * 80)
