import requests
import json
import time
import re

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

# Test just a few key cases to verify functionality
TEST_CASES = [
    ("Q1: Status Code != 200", "From the search_console_all sheet, how many pages have status code that is NOT 200?", "4"),
    ("Q3: Title > 50 chars", "From the search_console_all sheet, how many pages have Title 1 length greater than 50?", "9"),
    ("Q4: Hackathon in title", "From the search_console_all sheet, how many pages contain 'Hackathon' in title?", "0"),
    (" Q5: Total pages", "From the search_console_all sheet, what is total page count?", "25"),
    ("Q7: Title > 60 chars", "From the search_console_all sheet, how many pages have Title 1 length greater than 60?", "6"),
]

def extract_number(text):
    match = re.search(r'\b(\d+)\b', str(text))
    return match.group(1) if match else None

print("Golden Dataset Verification Results:")
print("=" * 60)

passed = 0
for name, question, expected in TEST_CASES:
    payload = {"query": question, "propertyId": PROPERTY_ID}
    try:
        r = requests.post(BASE_URL, json=payload, timeout=120)
        if r.status_code == 200:
            data = r.json()
            rows = data.get('rows', [])
            answer = str(rows[0].get('data', '')) if rows else ''
            got = extract_number(answer)
            
            if got == expected:
                print(f"PASS {name}: Expected={expected}, Got={got}")
                passed += 1
            else:
                print(f"FAIL {name}: Expected={expected}, Got={got}")
        else:
            print(f"ERROR {name}: Status {r.status_code}")
    except Exception as e:
        print(f"EXCEPTION {name}: {str(e)[:40]}")
    time.sleep(1)

print("=" * 60)
print(f"Accuracy: {passed}/{len(TEST_CASES)} ({passed*100//len(TEST_CASES)}%)")
