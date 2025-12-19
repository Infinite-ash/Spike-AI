# 🎬 Demo Script for Spike AI Backend Walkthrough

This script provides a step-by-step guide for demonstrating the Spike AI Backend system. Follow these instructions to record a comprehensive 5-7 minute demo video showcasing all three tiers.

---

## 🚀 Pre-Recording Checklist

- [ ] Server is running at `http://localhost:8080`
- [ ] `credentials.json` is properly configured
- [ ] GA4 Property ID is set in `.env` or will be passed in requests
- [ ] Google Sheets SEO data is accessible
- [ ] Terminal and browser are ready for recording

---

## 📋 Demo Flow (5-7 Minutes)

### **Introduction** (30 seconds)
```
"Hello, this is a demo of the Spike AI Backend for the Hackathon.
This system provides a unified API for querying Google Analytics 4 data
and SEO audit information using natural language. It supports multi-agent
orchestration across three tiers."
```

---

## 🔬 TIER 1: Analytics Agent (GA4)

**Goal**: Demonstrate live GA4 API integration with natural language queries.

### **Test Case 1: Basic Metrics**
**Query**: "How many users visited the site in the last 7 days?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "How many users visited the site in the last 7 days?"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "ga4_analytics",
    "insights": "In the last 7 days, there were [X] users...",
    "raw_data": [...],
    "metadata": {
      "date_range": "last 7 days",
      "metrics": ["activeUsers"]
    }
  }
}
```

**Narration**: "This query is routed to the Analytics Agent, which infers the metric (activeUsers) and date range (last 7 days), then fetches live data from GA4."

---

### **Test Case 2: Page-Level Breakdown**
**Query**: "Give me a daily breakdown of page views, users, and sessions for the /pricing page over the last 14 days."

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "Give me a daily breakdown of page views, users, and sessions for the /pricing page over the last 14 days."
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "ga4_analytics",
    "insights": "Daily breakdown for /pricing...",
    "raw_data": [
      {"date": "20241205", "screenPageViews": "X", "activeUsers": "Y", "sessions": "Z"},
      ...
    ]
  }
}
```

**Narration**: "The agent automatically detects multiple metrics, applies a page filter, and returns a time-series breakdown."

---

### **Test Case 3: Trend Analysis**
**Query**: "What are the top 5 pages by pageviews in the last 30 days?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "What are the top 5 pages by pageviews in the last 30 days?"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "ga4_analytics",
    "insights": "Top 5 pages by views...",
    "raw_data": [
      {"pagePath": "/home", "screenPageViews": "1234"},
      {"pagePath": "/about", "screenPageViews": "987"},
      ...
    ]
  }
}
```

---

### **Test Case 4: Handling Empty Data**
**Query**: "How many users came from the /nonexistent-page in the last 7 days?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "How many users came from the /nonexistent-page in the last 7 days?"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "ga4_analytics",
    "insights": "I cannot fully answer this question because the queried data returned no results...",
    "raw_data": []
  }
}
```

**Narration**: "The system gracefully handles empty datasets without hallucinating data."

---

### **Test Case 5: Multi-Dimension Query**
**Query**: "Break down sessions by device category for the last 14 days"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "Break down sessions by device category for the last 14 days"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "ga4_analytics",
    "insights": "Sessions by device category...",
    "raw_data": [
      {"deviceCategory": "mobile", "sessions": "X"},
      {"deviceCategory": "desktop", "sessions": "Y"}
    ]
  }
}
```

---

## 🔍 TIER 2: SEO Agent (Screaming Frog Data)

**Goal**: Demonstrate live Google Sheets access with filtering, aggregation, and structured output.

### **Test Case 6: Basic Filtering**
**Query**: "Which URLs do not use HTTPS?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Which URLs do not use HTTPS?"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "seo_audit",
    "insights": "Found X URLs not using HTTPS...",
    "rows": [
      {"Address": "http://example.com/page1"},
      {"Address": "http://example.com/page2"}
    ]
  }
}
```

**Narration**: "This query is routed to the SEO Agent, which downloads the live Screaming Frog sheet and filters based on URL protocol."

---

### **Test Case 7: Complex Conditions**
**Query**: "Which URLs do not use HTTPS and have title tags longer than 60 characters?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Which URLs do not use HTTPS and have title tags longer than 60 characters?"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "seo_audit",
    "insights": "Found X URLs matching criteria...",
    "rows": [...]
  }
}
```

---

### **Test Case 8: Aggregation**
**Query**: "How many pages have duplicate titles?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How many pages have duplicate titles?"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "seo_audit",
    "insights": "There are X pages with duplicate titles...",
    "count": X,
    "rows": [{"Title 1": "count"}, ...]
  }
}
```

---

### **Test Case 9: Missing Data Handling**
**Query**: "How many indexable pages have missing H1 tags?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How many indexable pages have missing H1 tags?"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "seo_audit",
    "insights": "Found X indexable pages with missing H1 tags...",
    "count": X
  }
}
```

---

### **Test Case 10: Status Code Analysis**
**Query**: "Show me all URLs with 404 status codes"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me all URLs with 404 status codes"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "seo_audit",
    "insights": "Found X URLs with 404 errors...",
    "rows": [{"Address": "...", "Status Code": 404}]
  }
}
```

---

## 🎯 TIER 3: Multi-Agent Orchestration

**Goal**: Demonstrate cross-agent fusion where both GA4 and SEO data are combined.

### **Test Case 11: GA4 + SEO Fusion**
**Query**: "What are the top 10 pages by views in the last 14 days, and what are their corresponding title tags?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "What are the top 10 pages by views in the last 14 days, and what are their corresponding title tags?"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "multi_agent_fusion",
    "insights": "Top 10 pages with SEO metadata...",
    "fusion_data": [
      {
        "pagePath": "/home",
        "screenPageViews": "1234",
        "title": "Home - Example Site",
        "title_length": 20
      },
      ...
    ]
  }
}
```

**Narration**: "This is a Tier 3 query. The orchestrator detects that both analytics and SEO data are needed, calls both agents, and merges the results."

---

### **Test Case 12: SEO + Analytics Combo**
**Query**: "Which of the top 5 most visited pages have missing meta descriptions?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "Which of the top 5 most visited pages have missing meta descriptions?"
  }'
```

**Expected Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "multi_agent_fusion",
    "insights": "X out of the top 5 pages have missing meta descriptions...",
    "rows": [...]
  }
}
```

---

### **Test Case 13: Performance + SEO**
**Query**: "Show me pages with high bounce rate and missing H1 tags"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "Show me pages with high bounce rate and missing H1 tags"
  }'
```

---

### **Test Case 14: Traffic + Technical Issues**
**Query**: "List all pages with more than 100 sessions that return 404 errors"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "List all pages with more than 100 sessions that return 404 errors"
  }'
```

---

### **Test Case 15: Comprehensive Analysis**
**Query**: "What are the top 3 landing pages by users, and do they have title tags under 60 characters?"

**Request**:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "516771120",
    "query": "What are the top 3 landing pages by users, and do they have title tags under 60 characters?"
  }'
```

---

## ⏱️ Timing Expectations

| Phase | Expected Time |
|-------|--------------|
| Server Startup (deploy.sh) | < 60 seconds |
| Health Check Response | < 2 seconds |
| GA4 Query (Tier 1) | 2-5 seconds |
| SEO Query (Tier 2) | 3-6 seconds |
| Multi-Agent Query (Tier 3) | 5-10 seconds |

---

## 🎬 Video Recording Tips

1. **Screen Layout**: Split screen showing terminal (left) and browser/Postman (right)
2. **Narration**: Explain what each query does BEFORE running it
3. **Response Highlight**: Point out key fields in the JSON response
4. **Error Handling**: Show at least one graceful failure (e.g., empty data)
5. **Live Data**: Emphasize that data is pulled in real-time from Google APIs

---

## ✅ Post-Recording Checklist

- [ ] All 15+ test cases demonstrated
- [ ] Each tier has at least 5 examples
- [ ] Live data pull is visible (GA4 API, Google Sheets)
- [ ] Error handling is shown
- [ ] Video is 5-7 minutes
- [ ] Audio is clear and professional

---

**Total Test Cases**: 15 (5 per tier)  
**Estimated Video Length**: 6-7 minutes  
**Live Data Sources**: GA4 API, Google Sheets
