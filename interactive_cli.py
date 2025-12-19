"""
Interactive SEO Agent CLI
=========================
A simple command-line interface to chat with the SEO Agent.
"""
import requests
import json
import time
import sys

BASE_URL = "http://localhost:8080/query"
PROPERTY_ID = "516771120"

def chat_loop():
    print("=" * 60)
    print("SEO AGENT INTERACTIVE CHAT")
    print("=" * 60)
    print("Type 'exit' or 'quit' to stop.")
    print("-" * 60)

    while True:
        try:
            user_input = input("\n📝 Ask a question: ").strip()
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit']:
                print("\nGoodbye! 👋")
                break

            print("\n🤖 Thinking...", end="", flush=True)
            
            payload = {"query": user_input, "propertyId": PROPERTY_ID}
            start = time.time()
            
            try:
                # 2 minute timeout for complex queries
                r = requests.post(BASE_URL, json=payload, timeout=120)
                duration = time.time() - start
                
                print(f"\r✅ Done ({duration:.1f}s)   ") # Overwrite "Thinking..."

                if r.status_code == 200:
                    data = r.json()
                    
                    # Extract answer (Data or Insights)
                    rows = data.get('rows', [])
                    insights = data.get('insights', 'No insights provided.')
                    
                    # If single number or short data, print it
                    val = None
                    if rows:
                        if 'data' in rows[0]:
                            val = rows[0]['data']
                        elif 'fusion_data' in rows[0]:
                            val = rows[0]['fusion_data']
                    
                    if val is not None:
                        print(f"\n📊 Result: {val}")
                        
                    print(f"\n💡 Insights:\n{insights}")
                    
                else:
                    print(f"\n❌ Error {r.status_code}: {r.text}")

            except requests.exceptions.Timeout:
                print(f"\n❌ Error: Request timed out (took > {time.time()-start:.0f}s).")
            except requests.exceptions.ConnectionError:
                print(f"\n❌ Error: Could not connect to server. Is it running?")
                
        except KeyboardInterrupt:
            print("\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"\n❌ Exception: {e}")

if __name__ == "__main__":
    chat_loop()
