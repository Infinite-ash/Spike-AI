# 📚 Technical Documentation - Spike AI Backend

## Table of Contents
1. [System Architecture](#system-architecture)
2. [Agent Reasoning Logic](#agent-reasoning-logic)
3. [API Contract](#api-contract)
4. [Data Flow](#data-flow)
5. [Expected Behavior](#expected-behavior)
6. [Error Handling Strategy](#error-handling-strategy)

---

## 1. System Architecture

### High-Level Overview

```mermaid
graph TD
    Client[Client/Evaluator] -->|POST /query| API[FastAPI Server :8080]
    API -->|Health Check| Health["/health endpoint"]
    API -->|Route Query| Orch[Orchestrator]
    
    Orch -->|Intent Classification| LLM[LLM - Gemini via LiteLLM]
    
    Orch -->|Intent: ga4_analytics| T1[Tier 1: Analytics Agent]
    Orch -->|Intent: seo_audit| T2[Tier 2: SEO Agent]
    Orch -->|Intent: fusion| T3[Tier 3: Multi-Agent]
    
    T1 -->|API Request| GA4[Google Analytics Data API]
    T2 -->|Download XLSX| Sheets[Google Sheets Export]
    T2 -->|Query via Service Account| SheetsAPI[Google Sheets API]
    
    T1 -->|Generate Summary| LLM
    T2 -->|Generate Code & Execute| Pandas[Pandas Engine]
    T2 -->|Summarize Results| LLM
    
    T3 -->|Coordinate| T1
    T3 -->|Coordinate| T2
    T3 -->|Merge Results| Fusion[Data Fusion Logic]
    
    LLM -->|Insights| Orch
    Orch -->|JSON Response| Client
```

### Component Breakdown

| Component | Responsibility | Technology |
|-----------|---------------|------------|
| **FastAPI Server** | HTTP API endpoint, request validation | FastAPI, Uvicorn |
| **Orchestrator** | Intent detection, agent routing, response aggregation | Python, OpenAI SDK (LiteLLM) |
| **Analytics Agent** | GA4 data fetching, metric inference, date parsing | google-analytics-data, structlog |
| **SEO Agent** | Google Sheets download, Pandas code generation, filtering | gspread, pandas, requests |
| **Multi-Agent Coordinator** | Cross-agent task decomposition, data fusion | Python (orchestrator) |
| **LLM Proxy** | Generative AI for NL understanding and summarization | LiteLLM (Gemini) |

---

## 2. Agent Reasoning Logic

### **Tier 1: Analytics Agent**

**Capabilities**:
- Infers GA4 metrics from natural language (e.g., "users" → `activeUsers`)
- Parses date ranges (e.g., "last 7 days", "October 2024")
- Detects dimensions (e.g., "by device", "by page")
- Applies filters (e.g., "for /pricing page")
- Validates field names against GA4 schema

**Workflow**:
1. **Input**: User query + GA4 property ID
2. **LLM Mapping**: Query → structured plan with metrics, dimensions, date range, filters
3. **API Call**: Construct `RunReportRequest` and call GA4 Data API
4. **Result Processing**: Convert response to JSON, handle empty data
5. **Summarization**: Generate natural language insights via LLM

**Example**:
- Query: "How many users visited in the last 7 days?"
- Plan: `{"metrics": ["activeUsers"], "date_range": "last 7 days"}`
- API: `runReport(dateRanges=[{"startDate": "7daysAgo", "endDate": "today"}], metrics=[{"name": "activeUsers"}])`

**Hallucination Prevention**:
- If GA4 returns empty data → respond with "I cannot fully answer this question because..."
- Never fabricate metrics or numbers

---

### **Tier 2: SEO Agent**

**Capabilities**:
- Downloads live Screaming Frog data from Google Sheets (XLSX export)
- Generates Pandas code dynamically based on natural language
- Supports filtering, grouping, aggregation, and conditional logic
- Handles missing/null data gracefully (NaN, None, empty strings)
- Returns structured JSON with `insights` + `rows`/`count`

**Workflow**:
1. **Input**: User query
2. **Sheet Download**: 
   - Try public export link first (fast)
   - Fallback to Google Sheets API with service account auth (private sheets)
3. **Code Generation**: LLM generates Pandas code to answer the query
4. **Execution**: Run code in a safe namespace, capture results
5. **Summarization**: LLM summarizes the output

**Example**:
- Query: "Which URLs do not use HTTPS and have title tags longer than 60 characters?"
- Generated Code:
  ```python
  result = df[
      (df['Address'].str.startswith('http://')) &
      (df['Title 1'].str.len() > 60)
  ][['Address', 'Title 1']]
  ```

**Safety**:
- Never executes arbitrary user code
- Sandboxed namespace (no file system access)
- Timeout protection (10s execution limit)

---

### **Tier 3: Multi-Agent Orchestration**

**Capabilities**:
- Detects queries requiring both GA4 and SEO data
- Decomposes task into sub-queries for each agent
- Calls agents in parallel or sequence
- Merges results based on common keys (e.g., `pagePath` ↔ `Address`)

**Workflow**:
1. **Intent Detection**: LLM classifies query as `multi_agent_fusion`
2. **Task Decomposition**: 
   - Extract GA4 sub-query (e.g., "top 10 pages by views")
   - Extract SEO sub-query (e.g., "title tags for these pages")
3. **Agent Execution**: Call both agents
4. **Data Fusion**: Join datasets on URL/path
5. **Response**: Return unified JSON

**Example**:
- Query: "What are the top 10 pages by views, and what are their title tags?"
- GA4 Sub-Query: "Top 10 pages by pageviews"
- SEO Sub-Query: "Title tags for URLs [list]"
- Fusion: Left join on `pagePath` = `Address`

---

## 3. API Contract

### **Endpoint**: `POST /query`

**Base URL**: `http://localhost:8080`

### Request Schema

```json
{
  "query": "string (required)",
  "property_id": "string (optional, defaults to env GA4_PROPERTY_ID)"
}
```

**Field Descriptions**:
- `query`: Natural language question (max 500 chars recommended)
- `property_id`: GA4 Property ID (e.g., "516771120"). Required for GA4 queries.

### Response Schema

```json
{
  "status": "success | error",
  "data": {
    "intent": "ga4_analytics | seo_audit | multi_agent_fusion | unknown",
    "insights": "string (natural language summary)",
    "raw_data": [array of objects] | null,
    "rows": [array of objects] | null,
    "count": integer | null,
    "metadata": {object} | null,
    "fusion_data": [array] | null
  },
  "error": "string (present only if status=error)"
}
```

**Field Descriptions**:
- `status`: Overall request status
- `intent`: Detected query type
- `insights`: Human-readable summary of findings
- `raw_data`: Raw GA4 API response (Tier 1)
- `rows`: Filtered/processed tabular data (Tier 2, 3)
- `count`: Aggregate count for counting queries
- `metadata`: Additional context (date ranges, metrics used)
- `fusion_data`: Merged GA4 + SEO data (Tier 3)

### Health Check: `GET /health`

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2024-12-19T13:00:00Z"
}
```

---

## 4. Data Flow

### **GA4 Analytics Flow**

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Orchestrator
    participant AnalyticsAgent
    participant GA4API
    participant LLM

    User->>API: POST /query {query, property_id}
    API->>Orchestrator: route_query()
    Orchestrator->>LLM: classify_intent(query)
    LLM-->>Orchestrator: "ga4_analytics"
    
    Orchestrator->>AnalyticsAgent: handle_query(query, property_id)
    AnalyticsAgent->>LLM: extract_metrics_and_dimensions(query)
    LLM-->>AnalyticsAgent: {metrics, dimensions, date_range, filters}
    
    AnalyticsAgent->>GA4API: runReport(RunReportRequest)
    GA4API-->>AnalyticsAgent: Report Response
    
    AnalyticsAgent->>LLM: summarize(data, query)
    LLM-->>AnalyticsAgent: insights
    
    AnalyticsAgent-->>Orchestrator: {insights, raw_data, metadata}
    Orchestrator-->>API: JSON Response
    API-->>User: 200 OK
```

### **SEO Audit Flow**

```mermaid
sequenceDiagram
    participant User
    participant Orchestrator
    participant SEOAgent
    participant GoogleSheets
    participant PandasEngine
    participant LLM

    User->>Orchestrator: "Which URLs have 404 errors?"
    Orchestrator->>LLM: classify_intent()
    LLM-->>Orchestrator: "seo_audit"
    
    Orchestrator->>SEOAgent: handle_query()
    SEOAgent->>GoogleSheets: download_sheet() [public or authenticated]
    GoogleSheets-->>SEOAgent: XLSX data
    
    SEOAgent->>LLM: generate_pandas_code(query, df_schema)
    LLM-->>SEOAgent: "df[df['Status Code'] == 404]"
    
    SEOAgent->>PandasEngine: exec(code)
    PandasEngine-->>SEOAgent: result_df
    
    SEOAgent->>LLM: summarize(result)
    LLM-->>SEOAgent: insights
    
    SEOAgent-->>Orchestrator: {insights, rows}
    Orchestrator-->>User: JSON Response
```

---

## 5. Expected Behavior

### Startup
- **Time**: Server must start within **60 seconds** (typically 15-30s)
- **Health Check**: `/health` endpoint responds within **2 seconds**
- **Logs**: Deployment script outputs clear progress indicators

### Query Response Times
| Query Type | Expected Latency |
|-----------|-----------------|
| GA4 (Tier 1) | 2-5 seconds |
| SEO (Tier 2) | 3-6 seconds |
| Multi-Agent (Tier 3) | 5-10 seconds |

### Error Conditions
- **Empty GA4 Data**: Returns `"I cannot fully answer..."` (no hallucination)
- **Invalid Property ID**: Returns `"error"` status with message
- **Sheet Download Failure**: Automatically retries with authentication
- **LLM Timeout**: Falls back to raw data without summary

### Validation Rules
- All GA4 metric/dimension names validated against schema
- Sheet columns verified before Pandas code execution
- JSON syntax checked before returning responses

---

## 6. Error Handling Strategy

### Authentication Errors

| Error | Cause | Resolution |
|-------|-------|-----------|
| `403 Forbidden (GA4)` | Service account lacks GA4 access | Grant service account "Viewer" role in GA4 property settings |
| `403 Forbidden (Sheets)` | Sheet not shared with service account | Share the Google Sheet with `client_email` from `credentials.json` |
| `Invalid credentials.json` | Malformed JSON or wrong file | Re-download Service Account key from Google Cloud Console |
| `API not enabled` | Google Analytics Data API disabled | Enable "Google Analytics Data API" in Cloud Console |

### Network/Timeout Errors

| Error | Cause | Resolution |
|-------|-------|-----------|
| `Connection timeout (GA4)` | Network issue or API outage | Verify internet connectivity; check Google API status |
| `Connection timeout (LiteLLM)` | LLM proxy unreachable | Verify `LITE_LLM_BASE_URL` is correct; check proxy status |
| `Sheet download failed` | Public link broken or rate limit | System auto-retries with authenticated method |
| `Query timeout` | LLM taking too long | System returns partial results or raw data |

### Data Validation Errors

| Error | Cause | Resolution |
|-------|-------|-----------|
| `Empty result set` | No data matches query criteria | System returns graceful message (no hallucination) |
| `Invalid metric name` | LLM suggested non-existent field | System validates and rejects; logs error |
| `Pandas execution error` | Generated code has syntax error | System catches exception, returns error to orchestrator |
| `Missing columns` | Sheet schema changed | System checks columns before execution; fails gracefully |

### Internal Errors

| Error | Cause | Resolution |
|-------|-------|-----------|
| `LLM quota exceeded` | API key limit reached | Check LiteLLM usage; contact organizers for new key |
| `Memory overflow` | Large dataset processing | System sets row limits on Pandas queries |
| `Orchestrator routing failure` | Intent detection unclear | System defaults to `unknown` intent, returns error |

---

## 📊 Performance Benchmarks

### Resource Usage (Typical)
- **Memory**: ~200-500 MB (idle), ~800 MB (peak query)
- **CPU**: <10% (idle), 20-50% (during LLM calls)
- **Disk**: ~100 MB (dependencies + cache)

### Concurrency
- **Max Concurrent Queries**: 10 (limited by LLM proxy)
- **Queue Handling**: FastAPI async (no blocking)

---

## 🔒 Security Considerations

1. **Credentials**: `credentials.json` must not be committed to Git
2. **API Keys**: LiteLLM key stored in `.env` only
3. **Code Execution**: Pandas code runs in sandboxed namespace (no `exec` of user input)
4. **Rate Limiting**: Not implemented (trust-based for hackathon)

---

## 📖 References

- [Google Analytics Data API Docs](https://developers.google.com/analytics/devguides/reporting/data/v1)
- [Screaming Frog Export Format](https://www.screamingfrog.co.uk/seo-spider/user-guide/exporting/)
- [LiteLLM Documentation](https://docs.litellm.ai/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

**Document Version**: 1.0  
**Last Updated**: 2024-12-19  
**Authors**: Spike AI Hackathon Team
