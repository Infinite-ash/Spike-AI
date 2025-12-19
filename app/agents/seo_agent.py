import pandas as pd
import structlog
import ast
import io
import requests
import json
import os
import re
from google.oauth2 import service_account
import google.auth.transport.requests
from app.utils.config import settings
from app.utils.llm import llm_client

logger = structlog.get_logger()

class SeoAgent:
    def __init__(self):
        self.sheet_url = self._normalize_sheet_url(settings.SEO_SHEET_URL)
        self.dfs = {}
        # Data will be loaded dynamically on each query to support evaluator sheet changes

    def _normalize_sheet_url(self, url: str) -> str:
        """
        Convert standard /edit URL to /export format for downloading.
        """
        if "/export?" in url:
            return url
        # Extract ID
        match = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", url)
        if match:
            sheet_id = match.group(1)
            # Log the conversion
            logger.info("converting_sheet_url", original=url, 
                       new=f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx")
            return f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx"
        return url

    def _get_authenticated_content(self, url: str) -> bytes:
        """
        Attempt to get content with Service Account auth if public access fails.
        """
        creds_path = settings.GOOGLE_APPLICATION_CREDENTIALS
        
        if not os.path.exists(creds_path):
            logger.warning("auth_creds_missing", path=creds_path)
            raise Exception("Public access failed and no credentials found.")

        try:
            scopes = ['https://www.googleapis.com/auth/spreadsheets.readonly']
            creds = service_account.Credentials.from_service_account_file(
                creds_path, scopes=scopes
            )
            req = google.auth.transport.requests.Request()
            creds.refresh(req)
            token = creds.token
            
            logger.info("retrying_with_auth")
            resp = requests.get(url, headers={"Authorization": f"Bearer {token}"})
            resp.raise_for_status()
            return resp.content
            
        except Exception as e:
            logger.error("auth_access_failed", error=str(e))
            raise

    def _load_data(self):
        """
        Load XLSX data as separate sheets. Support Public and Private (SA) sheets.
        """
        try:
            logger.info("loading_seo_data", url=self.sheet_url)
            
            # 1. Try Public Access First
            try:
                response = requests.get(self.sheet_url)
                response.raise_for_status()
                content = response.content
            except requests.exceptions.HTTPError as e:
                if e.response.status_code in [401, 403]:
                    # 2. Try Authenticated Access
                    logger.info("public_access_forbidden_trying_auth")
                    content = self._get_authenticated_content(self.sheet_url)
                else:
                    raise

            # Load all sheets
            self.dfs = pd.read_excel(io.BytesIO(content), sheet_name=None)
            
            # Normalize column names in all sheets
            for name, df in self.dfs.items():
                df.columns = [self._normalize_col(c) for c in df.columns]
                
            logger.info("seo_sheets_loaded", count=len(self.dfs), names=list(self.dfs.keys()))
            
        except Exception as e:
            logger.error("seo_data_load_failed", error=str(e))
            self.dfs = {} # Empty fallback

    def _normalize_col(self, col_name):
        import re
        normalized = re.sub(r'[^a-zA-Z0-9 ]', '', str(col_name))
        normalized = re.sub(r'\s+', '_', normalized.lower())
        return normalized
    
    def _validate_query_columns(self, query: str) -> dict:
        """
        Check if critical metrics/dimensions mentioned in query exist in loaded data.
        Returns: {"valid": bool, "missing": [columns], "reason": str}
        """
        query_lower = query.lower()
        
        # Keywords that require specific columns
        METRIC_REQUIREMENTS = {
            "ctr": ["ctr", "click_through_rate", "clickthrough"],
            "clicks": ["clicks"],
            "impressions": ["impressions"],
            "conversion": ["conversions", "conversion_rate"],
            "bounce": ["bounce_rate", "bounce"],
            "session duration": ["session_duration", "avg_session_duration"],
            "page views": ["pageviews", "page_views"],
        }
        
        missing = []
        for keyword, possible_cols in METRIC_REQUIREMENTS.items():
            if keyword in query_lower:
                # Check if ANY of the possible column variants exist
                found = False
                for sheet_name, df in self.dfs.items():
                    if any(col in df.columns for col in possible_cols):
                        found = True
                        break
                
                if not found:
                    missing.append(keyword.upper())
        
        if missing:
            return {
                "valid": False,
                "missing": missing,
                "reason": f"Cannot calculate metrics for {', '.join(missing)} - data not available in the dataset."
            }
        
        return {"valid": True, "missing": [], "reason": ""}

    async def run(self, query: str) -> dict:
        """
        Analyze SEO data using LLM-generated Pandas code on MULTIPLE SHEETS.
        Reloads data on every query to support dynamic sheet content changes.
        """
        # DYNAMIC LOADING: Reload sheet data on every query
        logger.info("seo_run_start", query=query, reloading_sheets=True)
        self._load_data()
        
        if not self.dfs:
            return {"error": "SEO data not available", "partial": True}

        # 1. Generate Code (with retry on failure)
        max_attempts = 2
        result = None
        
        for attempt in range(max_attempts):
            code = await self._generate_analysis_code(query)
            
            # 2. Execute Code
            try:
                result = self._execute_safe(code)
                
                # Convert result to dict/list for JSON serialization
                if isinstance(result, pd.DataFrame):
                    # Sanitize NaN/Infinity
                    result = result.replace([float('inf'), float('-inf')], None).fillna("")
                    data = result.head(50).to_dict(orient="records")
                elif isinstance(result, pd.Series):
                    result = result.replace([float('inf'), float('-inf')], None).fillna("")
                    data = result.to_dict()
                else:
                    data = str(result)
                
                # Success - break out of retry loop
                break
                    
            except ValueError as ve:
                # Check if this is a validation error (missing metrics)
                error_msg = str(ve)
                if "metrics not available" in error_msg:
                    logger.warning("query_rejected_missing_data", reason=error_msg)
                    
                    # Extract missing metrics from error
                    missing_part = error_msg.split(" metrics not available")[0]
                    
                    return {
                        "data": [],
                        "summary": f"I cannot answer this question because the dataset does not contain {missing_part} metrics. " +
                                  f"The SEO dataset includes technical attributes like titles, meta descriptions, status codes, canonicals, and H1 tags. " +
                                  f"For traffic/behavioral metrics like CTR, clicks, impressions, bounce rate, or conversions, please use the Analytics (GA4) agent.",
                        "partial": True
                    }
                else:
                    raise  # Re-raise if it's a different ValueError
                
            except Exception as e:
                logger.error("seo_code_execution_failed", error=str(e), code=code, attempt=attempt+1)
                
                if attempt < max_attempts - 1:
                    # Retry with a hint
                    logger.info("retrying_code_generation")
                    continue
                else:
                    # Final attempt failed
                    return {"error": f"Analysis failed: {str(e)}", "partial": True}

        # 3. Summarize
        summary = await self._summarize_results(query, data)

        return {
            "data": data,
            "summary": summary
        }

    async def _generate_analysis_code(self, query: str) -> str:
        """
        Ask LLM to write pandas code with INTELLIGENT sheet selection.
        Now includes data validation to prevent hallucinations.
        """
        # STEP 1: Validate data availability
        validation = self._validate_query_columns(query)
        if not validation["valid"]:
            logger.warning("query_validation_failed", missing=validation["missing"])
            
            # Return graceful refusal (code generation will not proceed)
            missing_str = ", ".join(validation["missing"])
            return f"# VALIDATION FAILED\nraise ValueError('{missing_str} metrics not available in dataset')"
        
        # STEP 2: Proceed with code generation if data is valid
        sheet_names = list(self.dfs.keys())
        
        # Build intelligent sheet guide
        sheet_guide = """
        PRIMARY SHEET: 'search_console_all' (address, status_code, title_1)
        - USE FOR: Status codes, titles, redirects, URL analysis, indexability (status==200)
        
        ONLY use other sheets if query SPECIFICALLY asks for:
        - Canonical Tags: 'canonicals_all' (columns: canonical_link_element_1)
        - Meta Robots / Directives: 'directives_all' (columns: meta_robots_1, x_robots_tag_1)
        - External Links: 'external_all' (columns: address, status_code)
        - Word Count / Readability: 'content_all' (columns: word_count, readability)
        - Meta Descriptions: 'meta_description_all' (columns: meta_description_1)
        - H1 Tags: 'h1_all' (columns: h1_1)
        
        CRITICAL COLUMN NAMES:
        - Canonical URL -> 'canonical_link_element_1'
        - Meta Robots -> 'meta_robots_1' (NOT meta_robots)
        - Meta Description -> 'meta_description_1'
        - Title -> 'title_1' (in search_console_all)
        """
        
        system_prompt = f"""
You are an expert SEO Data Analyst using Pandas.

AVAILABLE DATA:
{sheet_guide}

Available sheets: {sheet_names}

INTELLIGENT SHEET SELECTION RULES:
1. **DEFAULT**: ALWAYS use dfs['search_console_all'] for general queries
2. **ONLY switch sheets** if query explicitly mentions: H1, H2, meta description, canonical, robots, images
3. **Multi-sheet queries**: Merge on 'address' column using pd.merge()

COLUMN HANDLING:
- Column names are normalized: lowercase, underscores (e.g., 'title_1', 'status_code')
- NEVER assume derived columns exist ('title_length', 'indexability', 'noindex')
- Calculate lengths: .str.len()
- Handle nulls: .fillna('') or .dropna()
- Indexability: status_code == 200 (True) or != 200 (False)

CODE STRUCTURE EXAMPLES:

**Example 1: Simple (Single Sheet)**
Q: "How many pages have status code 301?"
Code: (dfs['search_console_all']['status_code'] == 301).sum()

**Example 2: Calculated Field (Single Sheet)**
Q: "URLs with title > 60 characters"
Code: dfs['search_console_all'][dfs['search_console_all']['title_1'].fillna('').str.len() > 60]

**Example 3: Protocol Check (Single Sheet)**  
Q: "Non-HTTPS URLs"
Code: dfs['search_console_all'][dfs['search_console_all']['address'].str.startswith('http://')]

**Example 4: Indexability (Single Sheet)**
Q: "Group pages by indexability" 
Code: dfs['search_console_all'].groupby(dfs['search_console_all']['status_code'] == 200).size()

**Example 5: Percentage (Single Sheet)**
Q: "Percentage of indexable pages"
Code: (dfs['search_console_all']['status_code'] == 200).sum() / len(dfs['search_console_all']) * 100

**Example 6: Assessment with Calculation**
Q: "Calculate percentage and assess SEO health"
Code: (dfs['search_console_all']['status_code'] == 200).sum() / len(dfs['search_console_all']) * 100

**Example 7: Multi-Sheet (ONLY if query asks for meta/h1/etc)**
Q: "Pages with title > 60 AND missing meta description"
Code: pd.merge(dfs['search_console_all'][dfs['search_console_all']['title_1'].fillna('').str.len() > 60], dfs['content_all'][['address', 'meta_description_1']], on='address', how='left').query('meta_description_1.isna() | meta_description_1 == ""')

SYNTAX REQUIREMENTS:
- RETURN RAW DATA/NUMBERS ONLY. Do not write text assessments (e.g., "Good", "Bad") in the code.
- If query asks to "assess", calculate the underlying number only.
- Use SINGLE-LINE expressions whenever possible.
- If you need variable assignment, ensure the LAST line is the result variable.
- For percentage: use division directly, not variables.

CRITICAL: Return ONLY executable Python code. No markdown, no explanations, no comments.
"""
        
        response = llm_client.generate([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ], temperature=0.0)
        
        # Aggressive Cleaning
        code = response.replace("```python", "").replace("```", "").strip()
        
        # Remove common prefixes LMs add
        if code.lower().startswith("code:"):
            code = code[5:].strip()
        if code.lower().startswith("python:"):
            code = code[7:].strip()
            
        logger.info("generated_seo_code", code=code)
        return code

    def _execute_safe(self, code: str):
        """
        Execute the generated code in a restricted scope.
        Supports both single expressions (compat) and multi-line statements.
        """
        local_vars = {"dfs": self.dfs, "pd": pd}
        
        try:
            # 1. Try pure eval first (fast path for simple expressions)
            return eval(code, {}, local_vars)
        except SyntaxError:
            pass # Fallback to complex execution logic
        except Exception as e:
             # Logic error in simple expression
             logger.error("seo_code_eval_error", error=str(e), code=code)
             return f"Error executing code: {str(e)}"

        # 2. Complex Execution (Multi-line / Statements)
        try:
            tree = ast.parse(code)
            if not tree.body:
                return None
                
            last_stmt = tree.body[-1]
            
            # If last line is an expression, we want to return its value
            if isinstance(last_stmt, ast.Expr):
                # Execute everything BEFORE the last line
                if len(tree.body) > 1:
                    # Compile and exec previous lines
                    pre_code = ast.Module(body=tree.body[:-1], type_ignores=[])
                    exec(compile(pre_code, filename="<string>", mode="exec"), {}, local_vars)
                
                # Eval the last line
                last_expr = ast.Expression(body=last_stmt.value)
                return eval(compile(last_expr, filename="<string>", mode="eval"), {}, local_vars)
            
            else:
                # Last line is not an expression (e.g. assignment or print)
                exec(code, {}, local_vars)
                # Try to return 'result' variable if it exists, else None
                return local_vars.get('result')

        except Exception as e:
            logger.error("seo_code_execution_error", error=str(e), code=code)
            return f"Error executing code: {str(e)}"

    async def _summarize_results(self, query, data):
        prompt = f"""
        User Question: {query}
        Analysis Result: {str(data)[:2500]}
        
        Summarize the findings in natural language.
        """
        return llm_client.generate([{"role": "user", "content": prompt}])

seo_agent = SeoAgent()
