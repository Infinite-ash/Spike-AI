import requests
import os

API_KEY = ""  # Set via environment variable
BASE_URL = "http://3.110.18.218"

def check_quota():
    print(f"Checking quota for key: {API_KEY[:5]}...{API_KEY[-4:]}")
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Minimal payload
    data = {
        "model": "gemini-2.5-flash",
        "messages": [{"role": "user", "content": "Hi"}],
        "max_tokens": 1
    }
    
    try:
        r = requests.post(f"{BASE_URL}/chat/completions", headers=headers, json=data, timeout=10)
        
        print(f"Status: {r.status_code}")
        print("--- Response Headers ---")
        for k, v in r.headers.items():
            # Filter for likely quota headers
            if any(x in k.lower() for x in ['limit', 'remaining', 'quota', 'balance', 'cost', 'reset']):
                print(f"{k}: {v}")
                
        # Some proxies return usage in the body
        if r.status_code == 200:
            body = r.json()
            usage = body.get("usage", {})
            print("--- Request Usage ---")
            print(usage)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_quota()
