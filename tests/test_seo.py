import asyncio
from app.agents.seo_agent import seo_agent

if __name__ == "__main__":
    # Test 1: Simple Filter
    print(f"Agent DF Shape: {seo_agent.df.shape if seo_agent.df is not None else 'None'}")
    print(f"Agent DF Columns: {list(seo_agent.df.columns) if seo_agent.df is not None else 'None'}")
    query1 = "Which URLs do not use HTTPS and have title tags longer than 60 characters?"
    print(f"Testing Query 1: {query1}")
    result1 = asyncio.run(seo_agent.run(query1))
    print(f"Summary: {result1.get('summary')}")
    print("-" * 20)

    # Test 2: Aggregation
    query2 = "Group all pages by indexability status and provide a count."
    print(f"Testing Query 2: {query2}")
    result2 = asyncio.run(seo_agent.run(query2))
    print(f"Summary: {result2.get('summary')}")
    print(f"Data: {result2.get('data')}")
