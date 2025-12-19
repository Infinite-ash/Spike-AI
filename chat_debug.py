"""
SEO Agent Debug Chat
====================
Interactive chat with routing visibility for testing and verification.
"""
import requests
import json
import time
import sys

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

def print_routing_info(data):
    """Extract and display routing information."""
    meta = data.get('meta', {})
    
    print("\n" + "="*60)
    print("ROUTING INFORMATION")
    print("="*60)
    print(f"Intent:          {meta.get('source', 'N/A')}")
    print(f"Routing Method:  {meta.get('routing_method', 'N/A')}")
    print(f"Request ID:      {meta.get('request_id', 'N/A')}")
    
    timings = meta.get('timings', {})
    print(f"Total Time:      {timings.get('total_ms', 0):.0f}ms")
    print(f"Agent Time:      {timings.get('agent_ms', 0):.0f}ms")
    print("="*60)

def chat_loop():
    print("=" * 60)
    print("SEO AGENT DEBUG CHAT (Routing Visualization)")
    print("=" * 60)
    print("Type 'exit' or 'quit' to stop.")
    print("-" * 60)

    while True:
        try:
            user_input = input("\n[ASK] Question: ").strip()
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit']:
                print("\nGoodbye!")
                break

            print("\n[INFO] Processing...", end="", flush=True)
            
            payload = {"query": user_input, "propertyId": PROPERTY_ID}
            start = time.time()
            
            try:
                r = requests.post(BASE_URL, json=payload, timeout=120)
                duration = time.time() - start
                
                print(f"\r[DONE] Completed in {duration:.1f}s   ")

                if r.status_code == 200:
                    data = r.json()
                    
                    # Show routing info
                    print_routing_info(data)
                    
                    # Extract answer
                    rows = data.get('rows', [])
                    insights = data.get('insights', 'No insights provided.')
                    
                    val = None
                    if rows:
                        if 'data' in rows[0]:
                            val = rows[0]['data']
                        elif 'fusion_data' in rows[0]:
                            val = rows[0]['fusion_data']
                    
                    if val is not None:
                        print(f"\n[RESULT] {val}")
                        
                    print(f"\n[INSIGHTS]\n{insights}")
                    
                else:
                    print(f"\n[ERROR] HTTP {r.status_code}: {r.text}")

            except requests.exceptions.Timeout:
                print(f"\n[ERROR] Request timed out")
            except requests.exceptions.ConnectionError:
                print(f"\n[ERROR] Could not connect to server. Is it running?")
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\n[EXCEPTION] {e}")

if __name__ == "__main__":
    chat_loop()
