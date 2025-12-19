# Spike AI Backend - Multi-Agent Analytics & SEO System

> **Production-ready AI backend for natural-language queries over Google Analytics 4 and SEO audit data.**

[![Tier 1](https://img.shields.io/badge/Tier_1-GA4_Analytics-blue)](#tier-1-analytics-agent)
[![Tier 2](https://img.shields.io/badge/Tier_2-SEO_Audit-green)](#tier-2-seo-agent)
[![Tier 3](https://img.shields.io/badge/Tier_3-Multi_Agent-purple)](#tier-3-multi-agent-orchestration)

---

## 🎯 Quick Start for Evaluators (m5.xlarge)

### Prerequisites
- **OS**: Linux (Ubuntu 20.04+ recommended)
- **Python**: 3.11 or higher
- **Credentials**: Valid `credentials.json` (Google Cloud Service Account) placed in repository root
- **APIs Enabled**: 
  - Google Analytics Data API
  - Google Analytics Admin API
  - Google Sheets API

### Deployment (< 60 seconds)

```bash
# 1. Clone/extract repository
cd spike-ai-backend

# 2. Ensure credentials.json is present
ls -la credentials.json

# 3. Run deployment script
chmod +x deploy.sh
./deploy.sh
```

**Expected Output**:
```
==========================================
✓ SERVER DEPLOYED SUCCESSFULLY
==========================================
Server is running at: http://0.0.0.0:8080
Health endpoint: http://localhost:8080/health
API endpoint: http://localhost:8080/query
```

### Verify Installation

```bash
# Health check
curl http://localhost:8080/health

# Test query (GA4)
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"property_id": "516771120", "query": "How many users visited in the last 7 days?"}'
```

---

## 📋 Pre-Deployment Checklist

Before running `deploy.sh`, ensure:

- [ ] `credentials.json` exists in the repository root
- [ ] Python 3.11+ is installed (`python3 --version`)
- [ ] Port 8080 is available
- [ ] Internet connectivity to Google APIs
- [ ] Service account has "Viewer" role on GA4 property
- [ ] Google Sheet is shared with service account email (for SEO queries)

---

## 🏗️ System Architecture

```mermaid
graph TD
    User[User/Evaluator] -->|POST /query| API[FastAPI Server :8080]
    API -->|Route Request| Orch[Orchestrator]
    Orch -->|Classify Intent| LLM[LLM - Gemini via LiteLLM]
    
    Orch -->|Intent: GA4| T1[Tier 1: Analytics Agent]
    Orch -->|Intent: SEO| T2[Tier 2: SEO Agent]
    Orch -->|Intent: Fusion| T3[Tier 3: Multi-Agent]
    
    T1 -->|Map & Query| GA4[Google Analytics 4 API]
    T2 -->|Download & Auth| Sheets[Google Sheets XLSX]
    T2 -->|Generate & Exec| Pandas[Pandas Engine]
    
    T1 -->|Summarize| LLM
    T2 -->|Summarize| LLM
    
    T3 -->|Coordinate| T1
    T3 -->|Coordinate| T2
    T3 -->|Merge| Fusion[Data Fusion]
    
    LLM -->|Insights| Orch
    Orch -->|JSON Response| User
```

### Component Stack
- **API Layer**: FastAPI + Uvicorn
- **Orchestration**: Intent detection, agent routing, response aggregation
- **Agents**: Analytics (GA4), SEO (Screaming Frog), Multi-Agent Coordinator
- **Data Sources**: Live GA4 API, Google Sheets (XLSX export)
- **LLM**: Gemini 2.5 Flash/Pro via LiteLLM proxy

---

## 🎯 Tier Capabilities

### Tier 1: Analytics Agent
**Live GA4 API Integration**

- Natural-language inference of metrics, dimensions, and date ranges
- Server-side validation of GA4 fields
- Graceful handling of empty/sparse datasets (no hallucination)

**Example Query**:
```json
{
  "property_id": "516771120",
  "query": "Give me a daily breakdown of page views, users, and sessions for the /pricing page over the last 14 days and summarize trends."
}
```

**Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "ga4_analytics",
    "insights": "Over the last 14 days, the /pricing page received...",
    "raw_data": [
      {"date": "20241205", "screenPageViews": "123", "activeUsers": "45", "sessions": "67"},
      ...
    ],
    "metadata": {
      "metrics": ["screenPageViews", "activeUsers", "sessions"],
      "dimensions": ["date"],
      "date_range": "last 14 days"
    }
  }
}
```

---

### Tier 2: SEO Agent
**Live Screaming Frog Data Analysis**

- Downloads data from Google Sheets (public or authenticated)
- Supports filtering, grouping, aggregation, and conditional logic
- Dynamic Pandas code generation for complex queries

**Example Query**:
```json
{
  "query": "Which URLs do not use HTTPS and have title tags longer than 60 characters?"
}
```

**Response**:
```json
{
  "status": "success",
  "data": {
    "intent": "seo_audit",
    "insights": "Found 12 URLs not using HTTPS with long title tags...",
    "rows": [
      {"Address": "http://example.com/page1", "Title 1": "Long Title Here..."},
      ...
    ],
    "count": 12
  }
}
```

---

### Tier 3: Multi-Agent Orchestration
**Cross-Agent Data Fusion**

- Automatic intent detection
- Multi-agent routing (GA4 + SEO)
- Unified response with merged data

**Example Query**:
```json
{
  "property_id": "516771120",
  "query": "What are the top 10 pages by views in the last 14 days, and what are their corresponding title tags?"
}
```

**Response**:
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

---

## 📖 API Documentation

### Endpoint: `POST /query`

**Request**:
```json
{
  "query": "Natural language question (required)",
  "property_id": "GA4 Property ID (optional, defaults to env variable)"
}
```

**Response** (Success):
```json
{
  "status": "success",
  "data": {
    "intent": "ga4_analytics | seo_audit | multi_agent_fusion",
    "insights": "Natural language summary",
    "raw_data": [...],      // GA4 raw response
    "rows": [...],          // SEO filtered rows
    "count": 42,            // Aggregate count
    "metadata": {...},      // Query context
    "fusion_data": [...]    // Merged GA4 + SEO
  }
}
```

**Response** (Error):
```json
{
  "status": "error",
  "error": "Error message description"
}
```

### Health Check: `GET /health`

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2024-12-19T13:00:00Z"
}
```

---

## 🔧 Configuration

### Environment Variables (`.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `SEO_SHEET_URL` | Google Sheet URL (browser or export link) | *(Hackathon default)* |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to Service Account JSON | `credentials.json` |
| `GA4_PROPERTY_ID` | Default GA4 Property ID | `516771120` |
| `LITE_LLM_BASE_URL` | LLM Proxy URL | `http://3.110.18.218` |
| `LITE_LLM_API_KEY` | LiteLLM API Key | *(Provided via email)* |

**Setup**:
```bash
cp .env.example .env
# Edit .env with your values
```

---

## 🔒 Assumptions & Requirements

### Environment
- **Python**: 3.11+ (validated by deploy.sh)
- **OS**: Linux (production) or Windows (development)
- **Memory**: Minimum 1 GB available
- **Network**: Outbound HTTPS to `googleapis.com` and LiteLLM proxy

### Credentials
- **credentials.json**: Must be valid Google Cloud Service Account key
- **Service Account Permissions**:
  - GA4 property: "Viewer" role
  - Google Sheets: Sheet shared with `client_email` from credentials
- **APIs Enabled** (in Google Cloud Console):
  - Google Analytics Data API
  - Google Analytics Admin API
  - Google Sheets API

### Performance
- **Startup Time**: < 60 seconds (typically 20-30s)
- **Query Latency**:
  - Tier 1 (GA4): 2-5 seconds
  - Tier 2 (SEO): 3-6 seconds
  - Tier 3 (Multi-Agent): 5-10 seconds

### Data Sources
- **GA4**: Live data via Google Analytics Data API (no caching)
- **SEO**: Live Google Sheets (refreshed on each query)

---

## 🚨 Troubleshooting

### Authentication Errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `403 Forbidden (GA4)` | Service account lacks access | Add service account email to GA4 property with "Viewer" role |
| `403 Forbidden (Sheets)` | Sheet not shared | Share Google Sheet with `client_email` from `credentials.json` |
| `credentials.json not found` | File missing | Place service account key in repository root |
| `Invalid credentials` | Malformed JSON | Re-download key from Google Cloud Console |

### Timeout Errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Connection timeout (GA4)` | Network issue | Verify internet; check `googleapis.com` reachability |
| `Connection timeout (LLM)` | Proxy unreachable | Verify `LITE_LLM_BASE_URL` in `.env` |
| `Query timeout` | LLM overloaded | Retry query; check LiteLLM API status |
| `Sheet download failed` | Rate limit or auth failure | System auto-retries with authenticated method |

### Deployment Errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Python 3.11+ required` | Wrong Python version | Install Python 3.11+ (`sudo apt install python3.11`) |
| `Port 8080 already in use` | Process holding port | `deploy.sh` auto-kills existing process |
| `Server failed to start` | Missing dependencies | Check `server.log` for details; re-run `deploy.sh` |

---

## 🧪 Testing & Validation

### Automated Testing
```bash
# SEO Agent tests (8 golden test cases)
./test_seo.ps1  # Windows
python tests/test_seo_agent.py  # Linux

# Comprehensive validation
python tests/test_final_validation.py
```

### Interactive Testing
```bash
# Terminal chat interface
./chat.ps1  # Windows
python interactive_cli.py  # Linux
```

### Demo Script
See [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for 15+ test queries (5 per tier) with expected responses.

---

## 📁 Repository Structure

```
spike-ai-backend/
├── deploy.sh                 # Production deployment script (Linux)
├── deploy.ps1                # Development deployment (Windows)
├── credentials.json          # Google Cloud Service Account key (gitignored)
├── requirements.txt          # Python dependencies
├── .env                      # Environment configuration (gitignored)
├── README.md                 # This file
├── TECHNICAL_DOCS.md         # Detailed architecture & API docs
├── DEMO_SCRIPT.md            # Video demo guide (15+ test cases)
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── agents/
│   │   ├── orchestrator.py  # Intent detection & routing
│   │   ├── analytics_agent.py  # Tier 1: GA4 agent
│   │   └── seo_agent.py     # Tier 2: SEO agent
│   └── utils/
│       ├── llm_client.py    # LiteLLM wrapper
│       └── config.py        # Settings & env loading
└── tests/
    ├── test_seo_agent.py    # SEO agent unit tests
    └── test_final_validation.py  # End-to-end tests
```

---

## 📚 Documentation

- **[TECHNICAL_DOCS.md](TECHNICAL_DOCS.md)**: System architecture, agent logic, API contract, data flows, error handling
- **[DEMO_SCRIPT.md](DEMO_SCRIPT.md)**: Step-by-step demo guide with 15+ test queries and expected responses
- **[DYNAMIC_LOADING_REPORT.md](DYNAMIC_LOADING_REPORT.md)**: GA4 dynamic credential loading validation

---

## 🎬 Demo Video Guide

For recording your 5-7 minute demo video, follow the structured script in [DEMO_SCRIPT.md](DEMO_SCRIPT.md).

**Key Points to Cover**:
1. Server deployment (`deploy.sh`)
2. Health check verification
3. **5 Tier 1 queries** (GA4 analytics)
4. **5 Tier 2 queries** (SEO audit)
5. **5 Tier 3 queries** (multi-agent fusion)
6. Error handling demonstration (empty data)

---

## 📊 Expected Behavior Summary

| Metric | Value |
|--------|-------|
| Deployment Time | < 60 seconds |
| Health Check Response | < 2 seconds |
| GA4 Query Latency | 2-5 seconds |
| SEO Query Latency | 3-6 seconds |
| Multi-Agent Latency | 5-10 seconds |
| Concurrent Requests | Up to 10 |

---

## 🔐 Security & Privacy

- `credentials.json` and `.env` are gitignored
- No user code execution (only LLM-generated Pandas code in sandboxed namespace)
- API key usage tracked via LiteLLM (hard limit: $100)

---

## 📞 Support

For hackathon-specific questions:
- Check [TECHNICAL_DOCS.md](TECHNICAL_DOCS.md) for detailed architecture
- Review [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for test case examples
- Examine `server.log` for runtime errors

---

## ✅ Deliverables Checklist (Problem Statement)

- [x] **Single POST API** at `/query` (port 8080)
- [x] **Live Data Sources**: GA4 API, Google Sheets
- [x] **Agent-Based Reasoning**: Orchestrator + 3 agents
- [x] **Extensible**: Modular design for new agents
- [x] **deploy.sh**: Automated deployment script
- [x] **README.md**: This comprehensive guide
- [x] **Architecture Diagram**: Mermaid diagram included
- [x] **Technical Documentation**: TECHNICAL_DOCS.md
- [x] **Demo Script**: DEMO_SCRIPT.md with 15+ test cases
- [x] **credentials.json**: Placeholder instructions

---

**License**: MIT  
**Hackathon**: Spike AI Builder Hackathon  
**Version**: 1.0.0  
**Last Updated**: 2024-12-19
