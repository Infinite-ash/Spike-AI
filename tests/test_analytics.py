import asyncio
from app.agents.analytics_agent import analytics_agent

# Use asyncio.run for async tests if running directly
if __name__ == "__main__":
    query = "How many active users yesterday?"
    print(f"Testing Query: {query}")
    
    try:
        # Run the async function
        result = asyncio.run(analytics_agent.run(query))
        
        print("\n--- Result ---")
        print(f"Summary: {result.get('summary')}")
        print(f"Data (First 2 rows): {result.get('data')[:2] if result.get('data') else 'No Data'}")
        
    except Exception as e:
        print(f"Test Failed: {e}")
