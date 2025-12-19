import requests
import json
import time
from difflib import SequenceMatcher

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

GOLDEN_CASES = [
    {"q": "How many pages have a status code that is NOT 200?", "expected": "4", "id": "SC_NOT_200"},
    {"q": "How many pages are missing Title 1?", "expected": "4", "id": "MISSING_TITLE"},
    {"q": "How many pages have a Title 1 length greater than 50?", "expected": "9", "id": "TITLE_GT_50"},
    {"q": "How many pages contain 'Hackathon' in the title?", "expected": "0", "id": "TITLE_HACKATHON"},
    {"q": "What is the total page count?", "expected": "25", "id": "TOTAL_PAGES"},
    {"q": "How many pages have Status Code equal to 301?", "expected": "4", "id": "SC_301"},
    {"q": "How many pages have a Title 1 length greater than 60?", "expected": "6", "id": "TITLE_GT_60"},
    {"q": "How many pages contain 'blog' in the URL?", "expected": "16", "id": "URL_BLOG"},
    {"q": "How many pages contain 'Spike' in the title?", "expected": "12", "id": "TITLE_SPIKE"}
]

def run_tests():
    print(f"🚀 Running Golden Dataset Verification ({len(GOLDEN_CASES)} cases)")
    print("=" * 60)
    
    passed = 0
    
    for case in GOLDEN_CASES:
        print(f"🧪 Test ID: {case['id']}")
        print(f"   Query: {case['q']}")
        print(f"   Expected: {case['expected']}")
        
        payload = {"query": case['q'], "propertyId": PROPERTY_ID}
        
        try:
            start = time.time()
            r = requests.post(BASE_URL, json=payload, timeout=120)
            duration = time.time() - start
            
            if r.status_code == 200:
                data = r.json()
                insights = str(data.get('insights', ''))
                rows = data.get('rows', [])
                
                # Try to extract a number from the rows or insights
                agent_answer = "Unknown"
                
                # Check directly for number in insights
                match = False
                if case['expected'] in insights:
                    match = True
                    agent_answer = f"Found '{case['expected']}' in insights"
                
                # Check logic output
                elif rows and 'data' in rows[0]:
                    val = str(rows[0]['data'])
                    if case['expected'] == val or case['expected'] in val:
                         match = True
                         agent_answer = f"Data Returned: {val}"
                    else:
                         agent_answer = f"Data Returned: {val}"
                else:
                     agent_answer = f"Insights: {insights[:50]}..."

                if match:
                    print(f"   Result: ✅ MATCH ({duration:.2f}s)")
                    passed += 1
                else:
                    print(f"   Result: ❌ FAIL - Got: {agent_answer}")
            else:
                print(f"   Result: ❌ ERROR {r.status_code}")
                
        except Exception as e:
            print(f"   Result: ❌ CRASH {e}")
            
        print("-" * 60)
        time.sleep(1)

    accuracy = (passed / len(GOLDEN_CASES)) * 100
    print(f"\n🏆 Final Accuracy: {accuracy:.2f}% ({passed}/{len(GOLDEN_CASES)})")

if __name__ == "__main__":
    run_tests()
