import requests
import json
import time

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

# Golden Dataset from search_console_all.csv (25 rows)
GOLDEN_CASES = [
    {
        "id": "Q1",
        "question": "From the search_console_all sheet, how many pages have a status code that is NOT 200?",
        "expected": "4",
        "context": "4 pages with status_code = 301"
    },
    {
        "id": "Q2",
        "question": "From the search_console_all sheet, how many pages are missing Title 1?",
        "expected": "4",
        "context": "Same 4 pages as Q1 (301 redirects have no titles)"
    },
    {
        "id": "Q3",
        "question": "From the search_console_all sheet, how many pages have a Title 1 length greater than 50 characters?",
        "expected": "9",
        "context": "9 pages with long titles"
    },
    {
        "id": "Q4",
        "question": "From the search_console_all sheet, how many pages contain 'Hackathon' in the title?",
        "expected": "0",
        "context": "Trap case: URL has /hackathon but title doesn't contain word"
    },
    {
        "id": "Q5",
        "question": "From the search_console_all sheet, what is the total page count?",
        "expected": "25",
        "context": "Total rows in the sheet"
    },
    {
        "id": "Q6",
        "question": "From the search_console_all sheet, how many pages have Status Code equal to 301?",
        "expected": "4",
        "context": "Same 4 redirects"
    },
    {
        "id": "Q7",
        "question": "From the search_console_all sheet, how many pages have a Title 1 length greater than 60 characters?",
        "expected": "6",
        "context": "6 pages with very long titles"
    },
    {
        "id": "Q8",
        "question": "From the search_console_all sheet, how many pages contain 'blog' in the URL address?",
        "expected": "16",
        "context": "Blog index, authors, posts, http/https variants"
    },
    {
        "id": "Q9",
        "question": "From the search_console_all sheet, how many pages have missing titles?",
        "expected": "4",
        "context": "Same as Q2"
    },
    {
        "id": "Q10",
        "question": "From the search_console_all sheet, how many pages contain 'Spike' in the title (case-insensitive)?",
        "expected": "12",
        "context": "Case-insensitive match"
    }
]

def extract_number(text):
    """Extract first number from text"""
    import re
    match = re.search(r'\b(\d+)\b', str(text))
    return match.group(1) if match else None

def run_verification():
    print("=" * 70)
    print("🧪 GOLDEN DATASET VERIFICATION (search_console_all - 25 Rows)")
    print("=" * 70)
    
    results = []
    passed = 0
    failed = 0
    
    for case in GOLDEN_CASES:
        print(f"\n{case['id']}: {case['question']}")
        print(f"   Expected: {case['expected']}")
        print(f"   Context: {case['context']}")
        
        payload = {"query": case['question'], "propertyId": PROPERTY_ID}
        
        try:
            start = time.time()
            r = requests.post(BASE_URL, json=payload, timeout=120)
            duration = time.time() - start
            
            if r.status_code == 200:
                data = r.json()
                insights = str(data.get('insights', ''))
                rows = data.get('rows', [])
                
                # Extract answer
                agent_answer = None
                if rows and isinstance(rows, list) and len(rows) > 0:
                    if 'data' in rows[0]:
                        agent_answer = str(rows[0]['data'])
                    elif isinstance(rows[0], dict):
                        # Try to find a numeric value
                        for val in rows[0].values():
                            agent_answer = str(val)
                            break
                
                # Also try insights
                if not agent_answer:
                    agent_answer = insights
                
                # Extract number
                extracted = extract_number(agent_answer)
                
                # Check match
                if extracted == case['expected']:
                    print(f"   ✅ PASS ({duration:.1f}s) - Agent returned: {extracted}")
                    passed += 1
                    results.append({"id": case['id'], "status": "PASS", "expected": case['expected'], "got": extracted})
                else:
                    print(f"   ❌ FAIL ({duration:.1f}s) - Expected: {case['expected']}, Got: {extracted}")
                    print(f"      Raw Answer: {agent_answer[:100]}")
                    failed += 1
                    results.append({"id": case['id'], "status": "FAIL", "expected": case['expected'], "got": extracted})
            else:
                print(f"   ❌ ERROR - Status {r.status_code}")
                failed += 1
                results.append({"id": case['id'], "status": "ERROR", "expected": case['expected'], "got": f"HTTP {r.status_code}"})
                
        except Exception as e:
            print(f"   ❌ EXCEPTION - {str(e)[:50]}")
            failed += 1
            results.append({"id": case['id'], "status": "EXCEPTION", "expected": case['expected'], "got": str(e)[:50]})
        
        time.sleep(1)  # Rate limiting
    
    # Final Report
    print("\n" + "=" * 70)
    print("📊 FINAL RESULTS")
    print("=" * 70)
    
    accuracy = (passed / len(GOLDEN_CASES)) * 100 if len(GOLDEN_CASES) > 0 else 0
    
    print(f"\n🎯 Accuracy: {accuracy:.1f}% ({passed}/{len(GOLDEN_CASES)} tests passed)")
    print(f"   ✅ Passed: {passed}")
    print(f"   ❌ Failed: {failed}")
    
    print("\n📋 Detailed Results:")
    for r in results:
        status_symbol = "✅" if r['status'] == "PASS" else "❌"
        print(f"   {status_symbol} {r['id']}: Expected={r['expected']}, Got={r['got']}")
    
    print("=" * 70)
    
    return accuracy, passed, failed

if __name__ == "__main__":
    run_verification()
