import requests
import time

BASE_URL = "http://localhost:8080"

def test_health():
    print("Checking Health...")
    try:
        r = requests.get(f"{BASE_URL}/health")
        print(r.json())
        assert r.status_code == 200
    except Exception as e:
        print(f"Health Check Failed: {e}")

def test_query(query, expected_source=None):
    print(f"\nQuery: {query}")
    payload = {"message": query, "property_id": "516771120"}
    
    start = time.time()
    try:
        r = requests.post(f"{BASE_URL}/query", json=payload)
        data = r.json()
        duration = time.time() - start
        
        print(f"Status: {r.status_code}")
        print(f"Source: {data.get('meta', {}).get('source')}")
        print(f"Insights: {data.get('insights')[:100]}...")
        
        if expected_source:
            if data.get('meta', {}).get('source') != expected_source:
                print(f"⚠️ Mismatch! Expected {expected_source}, got {data.get('meta', {}).get('source')}")
            else:
                print("✅ Source Match")
                
    except Exception as e:
        print(f"Query Failed: {e}")

if __name__ == "__main__":
    # Give server a moment if just started
    time.sleep(2)
    test_health()
    
    # GA4 Test
    test_query("How many active users yesterday?", "ga4")
    
    # SEO Test
    test_query("Count aggregate indexability status", "seo")
