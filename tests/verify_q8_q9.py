import requests
import json
import time

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

def test_query(title, query):
    print(f"\n=======================================================")
    print(f"TESTING {title}")
    print(f"Query: {query}")
    print(f"=======================================================")
    
    payload = {"query": query, "propertyId": PROPERTY_ID}
    
    try:
        start = time.time()
        # Increased timeout to handle potential fusion latency
        r = requests.post(BASE_URL, json=payload, timeout=120)
        duration = time.time() - start
        
        print(f"⏱️ Time Taken: {duration:.2f}s")
        print(f"🔢 Status Code: {r.status_code}")
        
        if r.status_code == 200:
            data = r.json()
            print("✅ SUCCESS")
            print("--- RESPONSE SAMPLE (First 500 chars) ---")
            print(json.dumps(data, indent=2)[:500] + "...")
            
            # Check specifically for fusion data structure
            rows = data.get('rows', [])
            print(f"\n📊 Rows Returned: {len(rows)}")
            
            if len(rows) > 0 and 'fusion_data' in rows[0]:
                print("✨ FUSION VERIFIED: Response contains merged GA4 + SEO data.")
        else:
            print("❌ FAILED")
            print(r.text)
            
    except Exception as e:
        print(f"❌ TEST EXCEPTION: {e}")

if __name__ == "__main__":
    # Q8
    test_query(
        "Q8 (Tier 3 - Complex Filter)", 
        "Which pages are in the top 20% by views but have missing or duplicate meta descriptions?"
    )
    
    # Q9
    test_query(
        "Q9 (Tier 3 - JSON Output)", 
        "Return the top 5 pages by views along with their title tags and indexability status in JSON format"
    )
