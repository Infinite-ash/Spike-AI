import structlog
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    RunReportRequest,
    DateRange,
    Dimension,
    Metric,
)
from app.utils.config import settings
from app.utils.llm import llm_client
from app.utils.mapping import GA4_METRICS, GA4_DIMENSIONS

logger = structlog.get_logger()

class AnalyticsAgent:
    def __init__(self):
        self.property_id = settings.GA4_PROPERTY_ID
        # Explicitly set env var for Google Client Library
        import os
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = settings.GOOGLE_APPLICATION_CREDENTIALS
        try:
            self.client = BetaAnalyticsDataClient()
            logger.info("ga4_client_initialized")
        except Exception as e:
            logger.error("ga4_client_init_failed", error=str(e))
            self.client = None

    async def run(self, query: str, property_id: str = None) -> dict:
        """
        Main entry point for Analytics Agent.
        1. Parse Query (LLM) -> Plan
        2. Validate Plan (Mapping)
        3. Execute GA4 Request
        4. Summarize Results (LLM)
        """
        # If property_id provided in request (Tier 1 rqmt), use it.
        # Otherwise fall back to env var (Dev/Default).
        # Note: PS says "For GA4-related queries, a property Id must be provided"
        # but also "The system must work without any code changes [when credential swapped]"
        # So we prioritize the argument.
        target_property = property_id if property_id else self.property_id
        
        logger.info("analytics_run_start", query=query, property=target_property)

        # 1. Parse Query using LLM
        plan = await self._plan_query(query)
        
        # 2. Execute GA4
        try:
            report_data = self._fetch_ga4_data(target_property, plan)
        except Exception as e:
            logger.error("ga4_query_failed", error=str(e))
            return {"error": f"Failed to fetch analytics data: {str(e)}", "partial": True}

        # 3. Summarize
        summary = await self._summarize_results(query, report_data)
        
        return {
            "data": report_data,
            "summary": summary
        }

    async def _plan_query(self, query: str) -> dict:
        """
        Ask LLM to extract metrics, dimensions, date range.
        Input: NL Query
        Output: JSON Plan
        """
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
        
        try:
            response = llm_client.generate([
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ])
            # Parse JSON (Strip markdown if present)
            import json
            raw = response.replace("```json", "").replace("```", "").strip()
            return json.loads(raw)
        except Exception as e:
            logger.error("plan_query_failed", error=str(e))
            # Fallback default
            return {
                "metrics": ["activeUsers"],
                "dimensions": ["date"],
                "date_range": {"start_date": "7daysAgo", "end_date": "today"}
            }

    def _fetch_ga4_data(self, property_id, plan):
        """
        Build and execute the RunReportRequest.
        """
        from app.utils.mapping import get_metric_api_name, get_dimension_api_name

        # Map and Validate (Allowlist check)
        api_dims = []
        for d in plan.get("dimensions", []):
            mapped = get_dimension_api_name(d)
            if mapped:
                api_dims.append(Dimension(name=mapped))
            else:
                # Try direct pass if it looks like an API name or log warning?
                # For strict allowlist, we skip or error. Let's skip validly.
                logger.warning("invalid_dimension_skipped", dimension=d)

        api_metrics = []
        for m in plan.get("metrics", []):
            mapped = get_metric_api_name(m)
            if mapped:
                api_metrics.append(Metric(name=mapped))
            else:
                 logger.warning("invalid_metric_skipped", metric=m)

        if not api_metrics:
            raise ValueError("No valid metrics found in plan")

        request = RunReportRequest(
            property=f"properties/{property_id}",
            dimensions=api_dims,
            metrics=api_metrics,
            date_ranges=[DateRange(
                start_date=plan["date_range"]["start_date"],
                end_date=plan["date_range"]["end_date"]
            )],
        )
        
        response = self.client.run_report(request)
        
        # Convert to list of dicts
        data = []
        for row in response.rows:
            item = {}
            for i, dim in enumerate(response.dimension_headers): # Check if response has headers
                 item[dim.name] = row.dimension_values[i].value
            for i, met in enumerate(response.metric_headers):
                 item[met.name] = row.metric_values[i].value
            data.append(item)
            
        return data  # Wait, logic above is slightly pseudo-code, need valid object access.
        
        # Correct iteration:
        result = []
        # Create headers lookup
        dim_headers = [header.name for header in response.dimension_headers]
        met_headers = [header.name for header in response.metric_headers]
        
        for row in response.rows:
            entry = {}
            for i, val in enumerate(row.dimension_values):
                entry[dim_headers[i]] = val.value
            for i, val in enumerate(row.metric_values):
                entry[met_headers[i]] = val.value
            result.append(entry)
            
        return result

    async def _summarize_results(self, query, data):
        """
        Ask LLM to interpret the data.
        """
        if not data:
            return "No data found for the requested period."
            
        prompt = f"""
        User Question: {query}
        Data: {str(data)[:2000]} (truncated)
        
        Provide a natural language answer summarizing the data accurately. 
        Focus on trends or key numbers requested.
        """
        return llm_client.generate([{"role": "user", "content": prompt}])

analytics_agent = AnalyticsAgent()
