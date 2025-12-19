import structlog
import time
import uuid
from app.utils.llm import llm_client
from app.agents.analytics_agent import analytics_agent
from app.agents.seo_agent import seo_agent

logger = structlog.get_logger()

class Orchestrator:
    def _classify_intent_hybrid(self, query: str, property_id: str = None) -> tuple[str, str]:
        """
        Hybrid classification with execution-order-aware fusion routing.
        Returns: (intent, method) where intent can be:
        - 'ga4' / 'seo' (single agent)
        - 'fusion_seo_first' (filter by SEO → quantify with GA)
        - 'fusion_ga_first' (rank by GA → audit with SEO)
        """
        query_lower = query.lower()
        
        # GA4 Keywords (Semantic Categories)
        GA_SIGNALS = [
            # Volume metrics
            "traffic", "users", "sessions", "visitors", "pageviews", "views",
            # Engagement metrics
            "bounce", "conversion", "ctr", "impressions", "clicks", "engagement",
            # Performance & Comparison (CRITICAL for fusion routing)
            "perform", "performing", "performance", "worse", "better", "compare", "comparison",
            # Dimensions
            "device", "city", "country", "source", "medium",
            # Temporal
            "yesterday", "last week", "trending", "spike", "today", "month"
        ]
        
        # SEO Keywords
        SEO_SIGNALS = [
            "title", "canonical", "meta", "description", "h1", "h2", "heading",
            "404", "301", "redirect", "status", "indexable", "robots",
            "crawl", "broken", "link", "sitemap", "word count", "thin", "missing"
        ]
        
        # Fusion patterns (execution order matters!)
        FUSION_SEO_FIRST_PATTERNS = [
            ("missing", "traffic"),  # "traffic to pages with missing X"
            ("404", "traffic"),
            ("broken", "traffic"),
            ("thin", "session"),  # "sessions for thin content pages"
            ("redirect", "traffic"),
            ("blocked", "appear"),  # "blocked by robots but appear in GA"
        ]
        
        FUSION_GA_FIRST_PATTERNS = [
            ("top", "seo"),  # "SEO issues on top pages"
            ("top", "title"),
            ("popular", "missing"),
            ("high traffic", "audit"),
            ("landing", "problem"),
            ("conversion", "seo"),  # "SEO issues on converting pages"
        ]
        
        # Out of Scope patterns (Content Generation)
        OUT_OF_SCOPE_PATTERNS = [
            ("write", "blog"),
            ("write", "post"),
            ("write", "article"),
            ("create", "blog"),
            ("generate", "article"),
            ("draft", "email"),
        ]
        
        ga_matches = sum(1 for kw in GA_SIGNALS if kw in query_lower)
        seo_matches = sum(1 for kw in SEO_SIGNALS if kw in query_lower)
        
        # Rule 1: Check for fusion patterns first (most specific)
        for pattern in FUSION_SEO_FIRST_PATTERNS:
            if all(p in query_lower for p in pattern):
                logger.info("routing_method", method="keyword", intent="fusion_seo_first", pattern=pattern)
                return "fusion_seo_first", "keyword"
        
        for pattern in FUSION_GA_FIRST_PATTERNS:
            if all(p in query_lower for p in pattern):
                logger.info("routing_method", method="keyword", intent="fusion_ga_first", pattern=pattern)
                return "fusion_ga_first", "keyword"
        
        # Rule 1.5: Content generation check (Fast path to refusal)
        for pattern in OUT_OF_SCOPE_PATTERNS:
            if all(p in query_lower for p in pattern):
                logger.info("routing_method", method="keyword", intent="out_of_scope", pattern=pattern)
                return "out_of_scope", "keyword"
        
        # Rule 2: Both keywords present → generic fusion (use LLM to determine order)
        if ga_matches >= 2 and seo_matches >= 2:
            logger.info("routing_method", method="llm_for_order", ga_score=ga_matches, seo_score=seo_matches)
            return self._classify_intent_llm(query, property_id), "llm"
        
        # Rule 3: Single-source queries (fast path)
        if ga_matches > 0 and seo_matches == 0:
            logger.info("routing_method", method="keyword", intent="ga4", ga_score=ga_matches)
            return "ga4", "keyword"
        
        if seo_matches > 0 and ga_matches == 0:
            logger.info("routing_method", method="keyword", intent="seo", seo_score=seo_matches)
            return "seo", "keyword"
        
        # Rule 4: Ambiguous → LLM
        logger.info("routing_method", method="llm_fallback")
        return self._classify_intent_llm(query, property_id), "llm"
    
    def _classify_intent_llm(self, query: str, property_id: str = None) -> str:
        """
        LLM-based classification with execution-order awareness.
        """
        prompt = f"""You are the Orchestrator for an SEO & Analytics Dashboard.

Available Tools:
1. Analytics_Agent (GA4): Traffic metrics (users, sessions, bounce rate, conversions, top pages)
2. SEO_Agent (Screaming Frog): Technical attributes (titles, status codes, canonicals, robots.txt, word count)

Query: "{query}"

Routing Logic:
- If traffic/metrics for specific TECHNICAL pages (e.g., "traffic to 404 pages"): "fusion_seo_first"
- If audit pages based on POPULARITY (e.g., "audit top 10 pages"): "fusion_ga_first"
- If strictly traffic: "ga4"
- If strictly technical: "seo"
- If content generation or general knowledge without data analysis: "out_of_scope"

Examples:
- "How many users visited?" → "ga4"
- "Which pages have 404 errors?" → "seo"
- "Traffic to pages with missing titles" → "fusion_seo_first"
- "SEO issues on top landing pages" → "fusion_ga_first"
- "Write a blog post about SEO" → "out_of_scope"

Return ONLY: ga4, seo, fusion_seo_first, fusion_ga_first, or out_of_scope
"""
        try:
            response = llm_client.generate(
                [{"role": "system", "content": "You are a precise orchestrator."},
                 {"role": "user", "content": prompt}],
                temperature=0.0
            )
            cleaned = response.strip().lower().replace("'", "").replace('"', "").replace("-", "_")
            
            if "fusion_seo_first" in cleaned or "both_seo_first" in cleaned:
                return "fusion_seo_first"
            if "fusion_ga_first" in cleaned or "both_analytics_first" in cleaned or "both_ga_first" in cleaned:
                return "fusion_ga_first"
            if "seo" in cleaned:
                return "seo"
            if "out_of_scope" in cleaned:
                return "out_of_scope"
            if "ga4" in cleaned or "ga" in cleaned or "analytics" in cleaned:
                return "ga4"
            
            # Fallback
            return "ga4" if property_id else "seo"
            
        except Exception as e:
            logger.error("llm_classification_failed", error=str(e))
            return "ga4"

    async def route_request(self, query_request: dict) -> dict:
        """
        Main orchestration logic.
        """
        request_id = str(uuid.uuid4())
        start_time = time.time()
        # Support both 'query' (spec) and 'message' (legacy/chat)
        query = query_request.get("query") or query_request.get("message")
        
        # Support both 'propertyId' (spec) and 'property_id' (legacy/internal)
        property_id = query_request.get("propertyId") or query_request.get("property_id")
        
        logger.info("orchestrator_start", request_id=request_id, query=query)
        
        if not query:
            return self._error_response(request_id, "Empty query provided")

        # 1. Classify Intent (Hybrid)
        intent, routing_method = self._classify_intent_hybrid(query, property_id)
        logger.info("intent_classified", intent=intent, method=routing_method)
        
        # 2. Route
        agent_start = time.time()
        result = {}
        source = intent
        routing_method_used = routing_method  # Store for response metadata
        
        try:
            if intent == "ga4":
                result = await analytics_agent.run(query, property_id=property_id)
            elif intent == "seo":
                result = await seo_agent.run(query)
            elif intent == "fusion_seo_first":
                # Pattern: Filter by SEO → Quantify with GA
                logger.info("fusion_execution", order="seo_first")
                
                # Step 1: SEO Agent identifies URLs
                seo_result = await seo_agent.run(query)
                
                # Validate SEO success
                if seo_result.get('partial', False) or not seo_result.get('data'):
                    result = {
                        "data": [],
                        "summary": seo_result.get('summary', 'SEO agent could not process this query'),
                        "partial": True
                    }
                else:
                    # Step 2: GA Agent quantifies
                    ga_result = await analytics_agent.run(query, property_id=property_id)
                    
                    # Validate GA success
                    if ga_result.get('partial', False) or ga_result.get('data') is None:
                        result = {
                            "data": [],
                            "summary": "I cannot fully answer this question. " + 
                                      seo_result.get('summary', '') + " However, traffic data (CTR, clicks, sessions) is not available.",
                            "partial": True
                        }
                    else:
                        # Both succeeded - proceed with synthesis
                        fusion_prompt = f"""
User Question: {query}

SEO Data (Technical Filter): {str(seo_result.get('data'))[:1500]}
GA4 Data (Traffic Metrics): {str(ga_result.get('data'))[:1500]}

Synthesize answer focusing on: Technical pages identified by SEO + their traffic impact.
"""
                        fusion_summary = llm_client.generate([{"role": "user", "content": fusion_prompt}])
                        
                        result = {
                            "data": {"seo": seo_result.get('data'), "ga4": ga_result.get('data')},
                            "summary": fusion_summary,
                            "partial": seo_result.get('partial', False) or ga_result.get('partial', False)
                        }
                
            elif intent == "fusion_ga_first":
                # Pattern: Rank by GA → Audit with SEO
                logger.info("fusion_execution", order="ga_first")
                
                # Step 1: GA Agent finds top pages
                ga_result = await analytics_agent.run(query, property_id=property_id)
                
                # Validate GA success
                if ga_result.get('partial', False) or ga_result.get('data') is None:
                    # Generate contextual error message
                    ga_summary = ga_result.get('summary', '')
                    
                    # Check if it's a missing metric issue
                    if 'CTR' in query or 'click-through' in query.lower():
                        helpful_msg = ("I cannot answer this question because **Click-Through Rate (CTR)** data is not available in the dataset. "
                                      "CTR is a Google Search Console metric. The current data includes Traffic (GA4) and Technical SEO (Screaming Frog), "
                                      "but not Search Console performance metrics.")
                    elif 'conversion' in query.lower() and 'not available' in ga_summary.lower():
                        helpful_msg = ("I cannot answer this because **Conversion** data is not configured in GA4 for this property. "
                                      "You would need to set up conversion events in GA4 first.")
                    else:
                        helpful_msg = f"I cannot fully answer this question. {ga_summary}"
                    
                    result = {
                        "data": [],
                        "summary": helpful_msg,
                        "partial": True
                    }
                else:
                    # Step 2: SEO Agent audits
                    seo_result = await seo_agent.run(query)
                    
                    # Validate SEO success
                    if seo_result.get('partial', False) or not seo_result.get('data'):
                        result = {
                            "data": [],
                            "summary": "I cannot fully answer this question. " +
                                      ga_result.get('summary', '') + " However, technical SEO data is not available.",
                            "partial": True
                        }
                    else:
                        # Both succeeded - proceed with synthesis
                        fusion_prompt = f"""
User Question: {query}

GA4 Data (Top Pages): {str(ga_result.get('data'))[:1500]}
SEO Data (Technical Audit): {str(seo_result.get('data'))[:1500]}

Synthesize answer focusing on: Top-performing pages + their SEO issues.
"""
                        fusion_summary = llm_client.generate([{"role": "user", "content": fusion_prompt}])
                        
                        result = {
                            "data": {"ga4": ga_result.get('data'), "seo": seo_result.get('data')},
                            "summary": fusion_summary,
                            "partial": ga_result.get('partial', False) or seo_result.get('partial', False)
                        }
            
            elif intent == "out_of_scope":
                result = {
                    "data": [],
                    "summary": "I am a Data Analysis Agent designed to audit technical SEO and analyze traffic performance. I cannot generate external content like blog posts, articles, or emails. Please ask me to analyze your data instead!",
                    "partial": True
                }
            else:
                # Fallback
                result = {"summary": "I am designed to answer GA4 and SEO questions. Please verify your query.", "data": []}

        except Exception as e:
            logger.error("agent_execution_failed", error=str(e))
            return self._error_response(request_id, str(e))
            
        agent_duration = (time.time() - agent_start) * 1000
        total_duration = (time.time() - start_time) * 1000
        
        # 3. Format Response (Schema Compliance)
        # Handle rows formatting - fusion returns dict, others return list
        data_field = result.get("data", [])
        if isinstance(data_field, list):
            rows = data_field
        elif isinstance(data_field, dict):
            # Fusion data - wrap it properly
            rows = [{"fusion_data": data_field}]
        else:
            rows = [{"data": str(data_field)}]
        
        response = {
            "meta": {
                "request_id": request_id,
                "source": source,
                "routing_method": routing_method_used,
                "propertyId": property_id or "default",
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "timings": {
                    "total_ms": round(total_duration, 2),
                    "agent_ms": round(agent_duration, 2)
                }
            },
            "rows": rows,
            "insights": result.get("summary", ""),
            "partial": result.get("partial", False),
            "errors": [result.get("error")] if result.get("error") else []
        }
        
        return response

    def _error_response(self, request_id, message):
        return {
            "meta": {"request_id": request_id, "source": "error", "timestamp": str(time.time())},
            "rows": [], "insights": "", "partial": False, "errors": [message]
        }

orchestrator = Orchestrator()
