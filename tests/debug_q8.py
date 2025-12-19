import requests
import json
import time

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

def test_q8():
    query = "Which pages are in the top 20% by views but have missing or duplicate meta descriptions?"
    print(f"--- Debugging Q8: {query} ---")
    
    # Payload
    payload = {"query": query, "propertyId": PROPERTY_ID}
    
    start = time.time()
    try:
        r = requests.post(BASE_URL, json=payload, timeout=120)
        duration = time.time() - start
        
        print(f"Status: {r.status_code}")
        print(f"Time: {duration:.2f}s")
        
        if r.status_code != 200:
            print("❌ ERROR RESPONSE:")
            print(r.text)
        else:
            data = r.json()
            print("✅ SUCCESS RESPONSE:")
            print(json.dumps(data, indent=2))
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_q8()
