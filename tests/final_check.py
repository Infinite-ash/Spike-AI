import requests
import time
import sys

BASE_URL = "http://localhost:8080"

def test_invalid_property():
    print("\n--- Test 2: Invalid Property ID (Permission Check) ---")
    payload = {
        "message": "How many users last week?", 
        "property_id": "999999999" # Deliberately wrong
    }
    try:
        r = requests.post(f"{BASE_URL}/query", json=payload)
        data = r.json()
        print(f"Status: {r.status_code}")
        errors = data.get("errors", [])
        print(f"Errors: {errors}")
        
        # We expect an error, not "No data"
        if errors and any("Permission" in e or "Resource not found" in e or "User does not have sufficient permissions" in e for e in errors):
            print("✅ PASS: Correctly reported permission/access error.")
        elif errors:
             print(f"✅ PASS: Reported an error as expected: {errors}")
        else:
             insights = data.get("insights", "")
             if "No data" in insights:
                 print("❌ FAIL: Returned 'No data' instead of Permission Error.")
             else:
                 print(f"⚠️ WARN: Unexpected response: {insights}")

    except Exception as e:
        print(f"❌ Exception: {e}")

def test_seo_data():
    print("\n--- Test 3: Real SEO Data Query ---")
    payload = {
        "message": "How many total URLs are in the dataset?"
    }
    try:
        r = requests.post(f"{BASE_URL}/query", json=payload)
        data = r.json()
        print(f"Status: {r.status_code}")
        insights = data.get("insights", "")
        print(f"Insights: {insights}")
        
        # Check for a number
        import re
        if re.search(r'\d+', insights):
            print("✅ PASS: Returned a number.")
        else:
            print("❌ FAIL: Did not return a clear number.")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    print("Waiting for server to ensure it is up...")
    # Simple health check loop
    for _ in range(10):
        try:
            r = requests.get(f"{BASE_URL}/health")
            if r.status_code == 200:
                print("Server is UP.")
                break
        except:
            time.sleep(2)
    else:
        print("❌ Server failed to start in time.")
        sys.exit(1)

    test_invalid_property()
    test_seo_data()
