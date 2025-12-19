import requests
import json
import time

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

def run_query(q_num, query):
    print(f"\n--- {q_num}: {query} ---")
    payload = {"query": query, "propertyId": PROPERTY_ID}
    try:
        r = requests.post(BASE_URL, json=payload, timeout=120)
        if r.status_code == 200:
            data = r.json()
            # Print the Insight (Summary) and the Data structure
            print(f"✅ Status: {r.status_code}")
            print(f"💡 Insights: {data.get('insights')}")
            print(f"📊 Data (First 2 items):")
            rows = data.get('rows', [])
            print(json.dumps(rows[:2], indent=2)) 
            if len(rows) > 2:
                print(f"... (and {len(rows)-2} more rows)")
        else:
            print(f"❌ Error {r.status_code}: {r.text}")
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    # Q6 (Tier 2)
    run_query("Q6", "Calculate the percentage of indexable pages on the site")
    
    # Q7 (Tier 3)
    run_query("Q7", "What are the top 10 pages by page views in the last 14 days, and what are their corresponding title tags?")
