import requests
import json
import time

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

TEST_CASES = [
    {
        "q": "How many pages have a First Title length greater than 60 characters?",
        "expected": "6",
        "context": "Ground Truth from DataFrame: title_1_length > 60 = 6"
    },
    {
        "q": "How many pages have a meta description length of 0?",
        "expected": "95",
        "context": "Ground Truth from DataFrame: meta_description_1_length == 0 = 95"
    },
    {
        "q": "How many pages returned a 301 status code in the response codes column?",
        "expected": "26",
        "context": "Ground Truth from DataFrame: response_codes_status_code == 301 = 26"
    }
]

def run():
    print("Running Manual Verification Cases...")
    print("-" * 50)
    
    for case in TEST_CASES:
        print(f"❓ Question: {case['q']}")
        print(f"ℹ️  Expectation: ~{case['expected']}")
        
        payload = {"query": case['q'], "propertyId": PROPERTY_ID}
        
        try:
            start = time.time()
            r = requests.post(BASE_URL, json=payload, timeout=120)
            duration = time.time() - start
            
            if r.status_code == 200:
                data = r.json()
                insights = data.get('insights', '')
                rows = data.get('rows', [])
                
                # Try to find the number in the rows or insights
                print(f"✅ Agent Response ({duration:.2f}s):")
                print(f"   Insights: {insights}")
                if rows and 'data' in rows[0]:
                    print(f"   Raw Data: {rows[0]['data']}")
                
                # Simple check
                if case['expected'] in str(insights) or case['expected'] in str(rows):
                     print("🎯 MATCH! Agent found the correct number.")
                else:
                     print("⚠️ CHECK: Agent answer differs. (Could be interpreting 'pages' differently e.g. HTML vs All)")
            else:
                print(f"❌ Error {r.status_code}: {r.text}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            
        print("-" * 50)

if __name__ == "__main__":
    run()
