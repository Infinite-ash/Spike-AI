import requests
import json
import time

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

def test_tab_queries():
    print("Testing Tab-Specific Logic...")
    
    # query 1: explicit mention of tab
    q1 = "How many pages are present in the 'response_codes_all' sheet?"
    print(f"\nQuery: {q1}")
    
    payload = {"query": q1, "propertyId": PROPERTY_ID}
    try:
        r = requests.post(BASE_URL, json=payload, timeout=120)
        print(f"Result: {r.json().get('insights')}")
        print(f"Data: {r.json().get('rows')}")
    except Exception as e:
        print(e)

    # query 2: explicit mention of another tab
    q2 = "How many pages are in the 'internal_all' sheet?"
    print(f"\nQuery: {q2}")
    
    payload = {"query": q2, "propertyId": PROPERTY_ID}
    try:
        r = requests.post(BASE_URL, json=payload, timeout=60)
        print(f"Result: {r.json().get('insights')}")
        print(f"Data: {r.json().get('rows')}")
    except Exception as e:
        print(e)

if __name__ == "__main__":
    test_tab_queries()
