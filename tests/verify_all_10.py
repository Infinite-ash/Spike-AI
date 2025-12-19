import requests
import json
import time
import re

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

# ALL 10 Golden Dataset Test Cases
ALL_TESTS = [
    ("Q1", "From the search_console_all sheet, how many pages have status code that is NOT 200?", "4"),
    ("Q2", "From the search_console_all sheet, how many pages are missing Title 1?", "4"),
    ("Q3", "From the search_console_all sheet, how many pages have Title 1 length greater than 50?", "9"),
    ("Q4", "From the search_console_all sheet, how many pages contain 'Hackathon' in the title?", "0"),
    ("Q5", "From the search_console_all sheet, what is the total page count?", "25"),
    ("Q6", "From the search_console_all sheet, how many pages have Status Code equal to 301?", "4"),
    ("Q7", "From the search_console_all sheet, how many pages have Title 1 length greater than 60?", "6"),
    ("Q8", "From the search_console_all sheet, how many pages contain 'blog' in the URL address?", "16"),
    ("Q9", "From the search_console_all sheet, how many pages have missing titles?", "4"),
    ("Q10", "From the search_console_all sheet, how many pages contain 'Spike' in the title?", "12"),
]

def extract_number(text):
    match = re.search(r'\b(\d+)\b', str(text))
    return match.group(1) if match else None

print("COMPLETE Golden Dataset Verification (ALL 10 Tests)")
print("=" * 70)

passed = 0
results = []

for qid, question, expected in ALL_TESTS:
    print(f"\n{qid}: {question[:60]}...")
    print(f"  Expected: {expected}")
    
    payload = {"query": question, "propertyId": PROPERTY_ID}
    try:
        start = time.time()
        r = requests.post(BASE_URL, json=payload, timeout=120)
        duration = time.time() - start
        
        if r.status_code == 200:
            data = r.json()
            rows = data.get('rows', [])
            answer = str(rows[0].get('data', '')) if rows else ''
            got = extract_number(answer)
            
            if got == expected:
                print(f"  PASS ({duration:.1f}s) - Got: {got}")
                passed += 1
                results.append(f"PASS {qid}: {got}")
            else:
                print(f"  FAIL ({duration:.1f}s) - Got: {got} (Expected: {expected})")
                results.append(f"FAIL {qid}: {got} != {expected}")
        else:
            print(f"  ERROR - Status {r.status_code}")
            results.append(f"ERROR {qid}: HTTP {r.status_code}")
    except Exception as e:
        print(f"  EXCEPTION - {str(e)[:50]}")
        results.append(f"EXCEPTION {qid}: {str(e)[:30]}")
    
    time.sleep(1)

print("\n" + "=" * 70)
print("FINAL RESULTS")
print("=" * 70)
accuracy = (passed * 100) // len(ALL_TESTS)
print(f"Accuracy: {passed}/{len(ALL_TESTS)} ({accuracy}%)")
print("\nDetailed Results:")
for r in results:
    print(f"  {r}")
