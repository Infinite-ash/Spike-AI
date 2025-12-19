import requests
import json
import time

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

SAMPLE_QUESTIONS = [
    # Tier 1 (Analytics)
    {"q": "Give me a daily breakdown of page views, users, and sessions for the /pricing page over the last 14 days", "tier": 1},
    {"q": "What are the top 5 traffic sources driving users to the pricing page in the last 30 days?", "tier": 1},
    {"q": "Calculate the average daily page views for the homepage over the last 30 days", "tier": 1},

    # Tier 2 (SEO)
    {"q": "Which URLs do not use HTTPS and have title tags longer than 60 characters?", "tier": 2},
    {"q": "Group all pages by indexability status", "tier": 2},
    {"q": "Calculate the percentage of indexable pages on the site", "tier": 2},

    # Tier 3 (Multi-agent/Complex)
    # Note: Tier 3 might require sequential calls or smart orchestration in the backend.
    # Our Orchestrator currently routes to ONE agent. 
    # For standard Spike AI Hackathon, often Tier 3 implies the orchestration layer itself handling the complexity 
    # OR the SEO agent having enough data (merged tabs) to answer these if they are purely SEO data-driven.
    # Let's see how our agents handle them. Questions 7, 8, 9 look largely SEO specific (Page Views is GA4, Title/Meta is SEO).
    # If they require JOINING GA4 + SEO, our current implementation might need the Orchestrator to fetch both?
    # Let's test standard routing first.
    
    {"q": "What are the top 10 pages by page views in the last 14 days, and what are their corresponding title tags?", "tier": 3},
    {"q": "Which pages are in the top 20% by views but have missing or duplicate meta descriptions?", "tier": 3},
    {"q": "Return the top 5 pages by views along with their title tags and indexability status in JSON format", "tier": 3}
]

def run_tests():
    print(f"Starting Verification of {len(SAMPLE_QUESTIONS)} Questions...\n")
    
    results = []
    
    for i, item in enumerate(SAMPLE_QUESTIONS):
        print(f"--- Q{i+1} (Tier {item['tier']}): {item['q']} ---")
        # Spec compliant payload
        payload = {"query": item['q'], "propertyId": PROPERTY_ID}
        
        start = time.time()
        try:
            r = requests.post(BASE_URL, json=payload, timeout=120)
            duration = time.time() - start
            
            if r.status_code == 200:
                data = r.json()
                source = data.get('meta', {}).get('source')
                insights = data.get('insights', 'No insights found')
                rows_count = len(data.get('rows', []))
                
                print(f"✅ Status: 200 | Time: {duration:.2f}s | Source: {source}")
                print(f"   Rows: {rows_count}")
                print(f"   Summary: {insights[:200]}...") # Truncate for display
                results.append(True)
            else:
                print(f"❌ Failed: Status {r.status_code}")
                print(f"   Body: {r.text}")
                results.append(False)
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            results.append(False)
        
        print("\n")
        time.sleep(1) # Be nice to the rate limiter

    print(f"Verification Complete. Passed: {sum(results)}/{len(results)}")

if __name__ == "__main__":
    run_tests()
