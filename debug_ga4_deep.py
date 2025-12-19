"""
Deep Debug: Trace exactly what's happening with GA4 API
"""
import asyncio
import json
import os
from app.utils.llm import llm_client
from app.utils.mapping import GA4_METRICS, GA4_DIMENSIONS, get_metric_api_name, get_dimension_api_name

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials.json"

from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import RunReportRequest, DateRange, Dimension, Metric

PROPERTY_ID = "516771120"
QUERY = "What are the top 10 pages by page views in the last 30 days"

async def main():
    print("=" * 70)
    print("DEEP DEBUG: GA4 API TRACE")
    print("=" * 70)
    print(f"\nQuery: {QUERY}")
    print(f"Property ID: {PROPERTY_ID}")
    
    # Step 1: What does the LLM produce as a plan?
    print("\n" + "-" * 70)
    print("STEP 1: LLM Query Plan")
    print("-" * 70)
    
    system_prompt = f"""
    You are an expert Google Analytics 4 Query Planner.
    Map the user's question to GA4 metrics and dimensions.
    
    ALLOWED METRICS: {list(GA4_METRICS.keys())}
    ALLOWED DIMENSIONS: {list(GA4_DIMENSIONS.keys())}
    
    Output valid JSON only:
    {{
        "metrics": ["api_metric_name"],
        "dimensions": ["api_dimension_name"],
        "date_range": {{ "start_date": "YYYY-MM-DD" or "today"/"yesterday"/"30daysAgo", "end_date": "today" }}
    }}
    
    Use 'active_users' for visitors/users.
    Use 'screenPageViews' for page views.
    If no date specified, default to last 28 days (start: "28daysAgo", end: "today").
    """
    
    response = llm_client.generate([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": QUERY}
    ])
    
    print(f"Raw LLM Response:\n{response}")
    
    raw = response.replace("```json", "").replace("```", "").strip()
    plan = json.loads(raw)
    print(f"\nParsed Plan: {json.dumps(plan, indent=2)}")
    
    # Step 2: What do the mappers produce?
    print("\n" + "-" * 70)
    print("STEP 2: Mapping Validation")
    print("-" * 70)
    
    for m in plan.get("metrics", []):
        mapped = get_metric_api_name(m)
        print(f"  Metric '{m}' -> {mapped}")
        
    for d in plan.get("dimensions", []):
        mapped = get_dimension_api_name(d)
        print(f"  Dimension '{d}' -> {mapped}")
    
    # Step 3: Execute raw GA4 API call
    print("\n" + "-" * 70)
    print("STEP 3: Raw GA4 API Call")
    print("-" * 70)
    
    client = BetaAnalyticsDataClient()
    
    # Build request manually
    api_metrics = []
    for m in plan.get("metrics", []):
        mapped = get_metric_api_name(m)
        if mapped:
            api_metrics.append(Metric(name=mapped))
            
    api_dims = []
    for d in plan.get("dimensions", []):
        mapped = get_dimension_api_name(d)
        if mapped:
            api_dims.append(Dimension(name=mapped))
    
    print(f"API Metrics: {[m.name for m in api_metrics]}")
    print(f"API Dimensions: {[d.name for d in api_dims]}")
    print(f"Date Range: {plan.get('date_range')}")
    
    if not api_metrics:
        print("\n❌ FAILURE: No valid metrics after mapping!")
        return
        
    request = RunReportRequest(
        property=f"properties/{PROPERTY_ID}",
        dimensions=api_dims,
        metrics=api_metrics,
        date_ranges=[DateRange(
            start_date=plan["date_range"]["start_date"],
            end_date=plan["date_range"]["end_date"]
        )],
    )
    
    print(f"\nExecuting request...")
    response = client.run_report(request)
    
    print(f"Row count: {len(response.rows)}")
    
    if response.rows:
        print("\nFirst 5 rows:")
        for i, row in enumerate(response.rows[:5]):
            dims = [v.value for v in row.dimension_values]
            mets = [v.value for v in row.metric_values]
            print(f"  {i+1}. Dims: {dims}, Metrics: {mets}")
    else:
        print("\n⚠️ GA4 API returned 0 rows!")
        print("This means either:")
        print("  1. The property has no pageview data for this date range")
        print("  2. The property ID is incorrect")
        print("  3. The credentials don't have access to this property")

if __name__ == "__main__":
    asyncio.run(main())
