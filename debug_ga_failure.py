import asyncio
import os
from app.agents.analytics_agent import AnalyticsAgent

# Setup
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials.json"
# GA4 Property ID from user context
PROPERTY_ID = "516771120" 

async def main():
    agent = AnalyticsAgent()
    query = "Return the top 5 pages by views along with their title tags and indexability status in JSON"
    
    print(f"Query: {query}")
    print("-" * 50)
    
    # Run GA4 Agent directly
    result = await agent.run(query, property_id=PROPERTY_ID)
    
    print("GA4 RESULT RAW:")
    print(result)
    
    # Check what the orchestrator would see
    if result.get('partial', False) or result.get('data') is None:
        print("\n❌ FAILURE (Orchestrator validation would fail)")
        print(f"Summary: {result.get('summary')}")
    else:
        print("\n✅ SUCCESS")

if __name__ == "__main__":
    asyncio.run(main())
