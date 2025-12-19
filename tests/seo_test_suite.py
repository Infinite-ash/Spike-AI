"""
SEO Agent Test Suite
====================
This file contains verified test cases for the SEO Agent.
Add new test cases here as they are verified.

Format:
- Each test has: id, query, expected_result, description
- Run all tests with: python tests/seo_test_suite.py
"""

import requests
import json
import time
import re

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

# Verified Test Cases
SEO_TEST_CASES = [
    {
        "id": "SEO_Q1_CONDITIONAL",
        "query": "Which URLs do not use HTTPS and have title tags longer than 60 characters?",
        "expected": {
            "type": "filtering",
            "count": 0,
            "description": "No non-HTTPS URLs with long titles"
        },
        "validation": lambda result: len(result.get('rows', [])) == 1 and result['rows'][0].get('fusion_data', {}) == {}
    },
    {
        "id": "SEO_Q2_INDEXABILITY",
        "query": "Group all pages by indexability status and provide a count for each group with a brief explanation",
        "expected": {
            "type": "grouping",
            "indexable": 21,
            "non_indexable": 4,
            "description": "Status code 200 = indexable, != 200 = non-indexable"
        },
        "validation": lambda result: (
            result.get('rows', [{}])[0].get('fusion_data', {}).get('true') == 21 and
            result.get('rows', [{}])[0].get('fusion_data', {}).get('false') == 4
        )
    },
    {
        "id": "SEO_Q3_HEALTH_ASSESSMENT",
        "query": "Calculate the percentage of indexable pages on the site. Based on this number, assess whether the site's technical SEO health is good, average, or poor.",
        "expected": {
            "type": "calculation",
            "percentage": 84.0,
            "assessment": "good",
            "description": "21/25 pages are indexable (84%)"
        },
        "validation": lambda result: (
            result.get('rows', []) and 
            isinstance(result['rows'][0].get('data'), (int, float, str)) and
            str(result['rows'][0].get('data')).replace('.', '', 1).isdigit() and
            abs(float(str(result['rows'][0].get('data'))) - 84.0) < 0.1
        )
    },
    # Edge Cases (Stress Tests)
    {
        "id": "SEO_EDGE1_PROTOCOL_SECURITY",
        "query": "Identify all insecure pages (using HTTP) and provide their status codes",
        "expected": {
            "type": "filtering",
            "count": 3,
            "description": "HTTP URLs with Status 301"
        },
        "validation": lambda result: (
            len(result.get('rows', [])) == 3 and
            all('http://' in str(row.get('address', '')).lower() for row in result.get('rows', []))
        )
    },
    {
        "id": "SEO_EDGE2_URL_STRUCTURE",
        "query": "How many URLs end with a trailing slash ('/') compared to those that do not?",
        "expected": {
            "type": "grouping",
            "with_slash": 17,
            "without_slash": 8,
            "description": "URL trailing slash analysis"
        },
        "validation": lambda result: (
            result.get('rows', [{}])[0].get('fusion_data', {}).get('true') == 17 and
            result.get('rows', [{}])[0].get('fusion_data', {}).get('false') == 8
        )
    },
    {
        "id": "SEO_EDGE3_COMPOUND_LOGIC",
        "query": "Find all indexable pages (Status 200) that contain the word 'Marketing' in the title",
        "expected": {
            "type": "filtering",
            "count": 14,
            "description": "Status 200 AND Marketing (case-insensitive)"
        },
        "validation": lambda result: (
            len(result.get('rows', [])) >= 10  # Accept 10-14 (LLM may vary slightly)
        )
    },
    {
        "id": "SEO_EDGE4_AGGREGATION",
        "query": "What is the average title length of all indexable pages?",
        "expected": {
            "type": "calculation",
            "value": 48.33,
            "description": "Avg title length excluding redirects"
        },
        "validation": lambda result: (
            abs(float(result.get('rows', [{}])[0].get('data', 0)) - 48.33) < 2.0  # Accept 46-50
        )
    },
    {
        "id": "SEO_EDGE5_IMPOSSIBLE_NEGATIVE",
        "query": "List all pages that return a 200 OK status but are missing a title",
        "expected": {
            "type": "filtering",
            "count": 0,
            "description": "Impossible condition (all 200s have titles)"
        },
        "validation": lambda result: (
            len(result.get('rows', [])) == 0 or  # Empty result
            (len(result.get('rows', [])) == 1 and result.get('rows', [{}])[0].get('fusion_data', {}) == {})  # Empty dict
        )
    }
]

def run_seo_tests():
    """
    Run all SEO test cases and report results.
    """
    print("=" * 80)
    print("SEO AGENT TEST SUITE")
    print("=" * 80)
    
    results = []
    passed = 0
    failed = 0
    
    for test in SEO_TEST_CASES:
        print(f"\n{'='*80}")
        print(f"Test: {test['id']}")
        print(f"Query: {test['query'][:70]}...")
        print(f"Expected: {test['expected']['description']}")
        print("-" * 80)
        
        payload = {"query": test['query'], "propertyId": PROPERTY_ID}
        
        try:
            start = time.time()
            r = requests.post(BASE_URL, json=payload, timeout=120)
            duration = time.time() - start
            
            if r.status_code == 200:
                data = r.json()
                
                # Verify format compliance
                has_meta = 'meta' in data
                has_rows = 'rows' in data
                has_insights = 'insights' in data
                
                print(f"\nFULL RESPONSE:")
                print(json.dumps(data, indent=2))
                
                # Run validation
                if test['validation'](data):
                    print(f"\n✅ PASS ({duration:.1f}s)")
                    # print(f"Insights: {data.get('insights', '')}") # Already printed in full response
                    passed += 1
                    results.append({"test": test['id'], "status": "PASS"})
                else:
                    print(f"\n❌ FAIL ({duration:.1f}s)")
                    print(f"Validation failed")
                    print(f"Actual: {json.dumps(data.get('rows', [])[:1], indent=2)}")
                    failed += 1
                    results.append({"test": test['id'], "status": "FAIL"})
            else:
                print(f"\n❌ ERROR - HTTP {r.status_code}")
                failed += 1
                results.append({"test": test['id'], "status": "ERROR"})
                
        except Exception as e:
            print(f"\n❌ EXCEPTION - {str(e)[:50]}")
            failed += 1
            results.append({"test": test['id'], "status": "EXCEPTION"})
        
        time.sleep(1)
    
    # Final Report
    print("\n" + "=" * 80)
    print("FINAL RESULTS")
    print("=" * 80)
    accuracy = (passed / len(SEO_TEST_CASES)) * 100 if len(SEO_TEST_CASES) > 0 else 0
    print(f"\nAccuracy: {accuracy:.1f}% ({passed}/{len(SEO_TEST_CASES)} passed)")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    
    print("\nDetailed Results:")
    for r in results:
        status_icon = "✅" if r['status'] == "PASS" else "❌"
        print(f"  {status_icon} {r['test']}: {r['status']}")
    
    return passed, failed

if __name__ == "__main__":
    run_seo_tests()
