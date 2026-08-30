# Vyaparmitra (व्यापारमित्र) 🚀
### Hyperlocal MSME Advisory, Credit Intelligence & Government Scheme Engine

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?style=flat&logo=python)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Build Status](https://img.shields.io/badge/tests-16%20passed-brightgreen.svg)]()

**Vyaparmitra** is a unified, production-ready backend engine engineered for Smart India Hackathon (SIH) and hyperlocal micro-enterprise enablement. It merges geospatial intelligence, demographic heuristics, competitor mapping, unit economics (break-even analysis), deterministic government scheme matching, post-loan WhatsApp health checks, and AI-driven opportunity scoring into a single, cohesive microservice architecture.

---

## 📑 Table of Contents
1. [System Architecture](#-system-architecture)
2. [Folder Structure](#-folder-structure)
3. [Implemented Features Matrix](#-implemented-features-matrix)
4. [Quickstart & Installation](#-quickstart--installation)
5. [API Reference & Sample Requests](#-api-reference--sample-requests)
6. [API Keys Specification](#-api-keys-specification)
7. [AI & ML Integration & Models](#-ai--ml-integration--models)
8. [Datasets Used & Recommended Sources](#-datasets-used--recommended-sources)
9. [Missing Features & Technical Gaps](#-missing-features--technical-gaps)
10. [Roadmap & Next Steps](#-roadmap--next-steps)
11. [Git & GitHub Pushing Instructions](#-git--github-pushing-instructions)

---

## 🏛 System Architecture

The following diagram illustrates how geospatial data, business logic, deterministic rule engines, and WhatsApp alert systems interconnect:

```
                      +-----------------------------+
                      |   Frontend (Leaflet/React)  |
                      +--------------+--------------+
                                     |
              +----------------------+----------------------+
              |                      |                      |
              v                      v                      v
    [POST /market-analysis]  [POST /competitors]   [POST /breakeven]
              |                      |                      |
              | (OSM Overpass API)   | (Categorized OSM)    | (Fixed / Margin)
              v                      v                      v
    +-------------------+  +-------------------+  +-------------------+
    | Geo-Data &        |  | Competitor        |  | Break-Even &      |
    | Demographic Engine|  | Discovery Engine  |  | 6-Month Forecast  |
    +---------+---------+  +---------+---------+  +---------+---------+
              |                      |                      |
              +----------------------+----------------------+
                                     |
                                     v
                       +---------------------------+
                       |  AI/ML Analytics Layer    |
                       | - Demand-Supply Gap       |
                       | - Hyperlocal Opportunity  |
                       | - Factual Grounded SWOT   |
                       +-------------+-------------+
                                     |
              +----------------------+----------------------+
              |                                             |
              v                                             v
+-----------------------------+               +-----------------------------+
| Government Schemes Engine   |               | Post-Loan Health Monitoring |
| - Deterministic Matching    |               | - 3-Question WhatsApp Survey|
| - Condition Explanation     |               | - Tokenized Reply Parser    |
| - Side-by-Side Comparison   |               | - Automated Mentor Alerts   |
+-----------------------------+               | - APScheduler Broadcast     |
                                              +-----------------------------+
```

---

## 📂 Folder Structure

```
Vyaparmitra/
├── .env.example                    # Environment variable configuration template
├── .gitignore                      # Git ignore rules for virtualenvs, caches & DBs
├── README.md                       # Comprehensive documentation and roadmap
├── requirements.txt                # Unified production dependencies
├── run.bat                         # 1-click Windows runner (auto-venv + deps + server)
├── app/
│   ├── __init__.py
│   ├── main.py                     # Unified FastAPI application, CORS, lifespan & router wiring
│   ├── config.py                   # Central pydantic-settings environment configuration
│   ├── database.py                 # Thread-safe SQLite connection & schema initialization
│   ├── core/                       # Core shared mathematical & caching utilities
│   │   ├── __init__.py
│   │   ├── geo.py                  # Haversine distance calculations & spatial rounding
│   │   └── cache.py                # Thread-safe in-memory TTLCache singletons
│   ├── data/                       # Configurable static datasets (No Python code edit needed)
│   │   ├── schemes.json            # Deterministic criteria for PMEGP, PMFME, MUDRA
│   │   └── schemes_comparison.yaml # Matrix comparison table for UI tables
│   ├── schemas/                    # Pydantic request & response validation contracts
│   │   ├── __init__.py
│   │   ├── geo.py                  # Market analysis & population models
│   │   ├── competitor.py           # Competitor search contracts
│   │   ├── breakeven.py            # Break-even and ramp projection models
│   │   ├── schemes.py              # Scheme matching, explanation & comparison schemas
│   │   ├── health_checks.py        # Loans, WhatsApp survey & mentor alert models
│   │   └── analytics.py            # Demand-supply gap, opportunity score, SWOT schemas
│   ├── services/                   # Modular business logic services
│   │   ├── __init__.py
│   │   ├── overpass.py             # OpenStreetMap Overpass client with fallback cache
│   │   ├── population.py           # Settlement heuristic and radial demographic engine
│   │   ├── competitor.py           # OSM category mapping, keyword hints, distance sorter
│   │   ├── breakeven.py            # Unit economics and 6-month ramp projection
│   │   ├── rules_engine.py         # Deterministic scheme matching & condition evaluator
│   │   ├── schemes_matrix.py       # Scheme comparison loader from YAML
│   │   ├── whatsapp.py             # Twilio WhatsApp client + zero-cred DEMO_MODE
│   │   ├── health_checks.py        # Survey sender, token parser, mentor alert trigger
│   │   ├── scheduler.py            # APScheduler periodic survey background broadcaster
│   │   └── analytics.py            # Demand-Supply gap, Opportunity scoring & Grounded SWOT
│   └── routers/                    # Clean modular API controllers
│       ├── __init__.py
│       ├── geo.py                  # Market analysis & POI endpoints
│       ├── competitor.py           # Competitor mapping endpoints
│       ├── breakeven.py            # Break-even endpoints
│       ├── schemes.py              # Schemes match, explain, list & comparison
│       ├── health_checks.py        # Loans, survey dispatch, replies & alerts
│       └── analytics.py            # Gap detection, opportunity score & SWOT
└── tests/                          # Comprehensive pytest test suite (16 test cases)
    ├── __init__.py
    ├── conftest.py                 # Isolated temp SQLite DB fixture & TestClient
    ├── test_geo.py                 # Spatial extraction & population tests
    ├── test_competitor.py          # Competitor category parsing & distance tests
    ├── test_breakeven.py           # Break-even & 6-month projection tests
    ├── test_schemes.py             # Scheme match, explain & matrix comparison tests
    ├── test_health_checks.py       # Loan creation, WhatsApp survey & mentor alerts tests
    └── test_analytics.py           # Gap detection, opportunity index & SWOT tests
```

---

## 🧩 Implemented Features Matrix

| Feature # | Feature Name | Endpoint(s) | Role Origin | Status |
|---|---|---|---|---|
| **#1** | Spatial POI Extraction | `POST /api/v1/market-analysis` | Backend Dev 1 | ✅ Completed & Cached |
| **#2** | Demographic Population Engine | `POST /api/v1/market-analysis` | Backend Dev 1 | ✅ Completed (Census proxy) |
| **#3** | Hyperlocal Competitor Mapping | `POST /api/v1/competitors` | Backend Dev 2 | ✅ Completed & Distance-sorted |
| **#4** | Demand-Supply Gap Detection | `POST /api/v1/analytics/gap-analysis` | AI/ML Lead | ✅ Completed |
| **#5** | Hyperlocal Opportunity Scoring | `POST /api/v1/analytics/opportunity-score` | AI/ML Lead | ✅ Completed (Composite 0-100) |
| **#6** | Grounded SWOT Analysis | `POST /api/v1/analytics/swot` | AI/ML Lead | ✅ Completed (Grounded + Gemini) |
| **#8** | Break-Even Analysis & Projections | `POST /api/v1/breakeven` | Backend Dev 2 | ✅ Completed (6-Month Ramp) |
| **#9** | Post-Loan WhatsApp Health Check | `POST /api/v1/health-checks/send/{id}`<br>`POST /api/v1/health-checks/respond`<br>`GET /api/v1/alerts` | Backend Dev 3 | ✅ Completed (DEMO & Twilio) |
| **#10** | Deterministic Scheme Matching | `POST /api/v1/schemes/match` | Backend Dev 3 | ✅ Completed (`schemes.json`) |
| **#11** | Scheme Comparison Matrix | `GET /api/v1/schemes/comparison` | Backend Dev 2 | ✅ Completed (`schemes.yaml`) |
| **#12** | Condition-by-Condition Audit | `POST /api/v1/schemes/explain` | Backend Dev 3 | ✅ Completed (Actual vs Expected) |

*Note: All endpoints are accessible both under `/api/v1/...` and `/api/...` for 100% backward compatibility with all frontend tracks.*

---

## ⚡ Quickstart & Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager

### 1-Click Launch on Windows
Simply double-click or run:
```bat
run.bat
```
*(This automatically creates `.venv`, installs requirements, copies `.env.example` to `.env` if missing, and boots the Uvicorn server.)*

### Manual Installation
```bash
# 1. Create and activate virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup configuration
cp .env.example .env

# 4. Run server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Access Interactive Documentation
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc UI**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
- **Health Check**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

### Running Automated Test Suite
```bash
python -m pytest -v
```
*(All 16 unit and integration test cases run in an isolated SQLite memory database with no external network side-effects).*

---

## 📡 API Reference & Sample Requests

### 1. Geospatial & Population Analysis
```bash
curl -X POST http://127.0.0.1:8000/api/v1/market-analysis \
  -H "Content-Type: application/json" \
  -d '{"lat": 18.5204, "lng": 73.8567, "radius_km": 5.0}'
```
**Response Preview:**
```json
{
  "status": "success",
  "source": "live_spatial_engine",
  "data": {
    "center_coordinates": {"lat": 18.5204, "lng": 73.8567},
    "radius_km": 5.0,
    "population_snapshot": {
      "estimated_population": 14250,
      "data_year": 2024,
      "label": "Estimated Population (Census/Spatial Proxy)"
    },
    "metrics": {
      "total_shops": 28,
      "schools_colleges": 6,
      "settlements_count": 4,
      "total_pois_analysed": 38
    },
    "pois": [
      {
        "id": 1048291,
        "name": "Shree Ganesh Kirana Store",
        "lat": 18.5241,
        "lng": 73.8592,
        "category": "shop",
        "distance_meters": 480.5
      }
    ]
  }
}
```

---

### 2. Hyperlocal Competitor Discovery
```bash
curl -X POST http://127.0.0.1:8000/api/v1/competitors \
  -H "Content-Type: application/json" \
  -d '{
        "category": "dairy",
        "lat": 19.9975,
        "lng": 73.7898,
        "radius_km": 5.0
      }'
```
**Response:**
```json
{
  "category": "dairy",
  "count": 2,
  "competitors": [
    { "name": "Gokul Dairy Outlet", "lat": 20.0021, "lng": 73.7910, "distance_km": 0.62 },
    { "name": "Amul Milk Parlour", "lat": 20.0158, "lng": 73.7822, "distance_km": 2.41 }
  ]
}
```

---

### 3. Break-Even Analysis & 6-Month Projection
```bash
curl -X POST http://127.0.0.1:8000/api/v1/breakeven \
  -H "Content-Type: application/json" \
  -d '{
        "fixed_cost": 20000,
        "profit_per_unit": 100,
        "include_projection": true
      }'
```
**Response:**
```json
{
  "fixed_cost": 20000.0,
  "profit_per_unit": 100.0,
  "breakeven_units": 200.0,
  "projection": [
    { "month": 1, "cumulative_units": 33.33, "breakeven_reached": false },
    { "month": 2, "cumulative_units": 66.67, "breakeven_reached": false },
    { "month": 6, "cumulative_units": 200.0, "breakeven_reached": true }
  ]
}
```

---

### 4. Deterministic Government Scheme Matching
```bash
curl -X POST http://127.0.0.1:8000/api/v1/schemes/match \
  -H "Content-Type: application/json" \
  -d '{
        "business_type": "Food Processing",
        "project_cost": 800000,
        "location": "Rural",
        "category": "Eligible Category"
      }'
```
**Response:**
```json
{
  "profile": {
    "business_type": "Food Processing",
    "project_cost": 800000.0,
    "location": "Rural",
    "category": "Eligible Category"
  },
  "matched_scheme_ids": ["PMFME", "PMEGP", "MUDRA"],
  "results": [
    {
      "scheme_id": "PMFME",
      "scheme_name": "PM Formalisation of Micro Food Processing Enterprises (PMFME)",
      "passed": true,
      "score": 100.0,
      "conditions": [
        {"condition": "Business type matches", "passed": true},
        {"condition": "Project cost is within configured range", "passed": true},
        {"condition": "Location condition matches", "passed": true},
        {"condition": "Category condition matches", "passed": true},
        {"condition": "Final eligibility subject to government/lender verification", "passed": true}
      ],
      "disclaimer": "Demo criteria only. Final eligibility is subject to government/lender verification."
    }
  ],
  "mandatory_disclaimer": "Final eligibility is subject to government/lender verification."
}
```

---

### 5. Post-Loan WhatsApp Health Checks & Mentor Alerts
```bash
# Step 1: Register loan
curl -X POST http://127.0.0.1:8000/api/v1/loans \
  -H "Content-Type: application/json" \
  -d '{"user_id":"u1","phone_number":"+919999999999","business_name":"Kisan Dairy","loan_amount":150000}'

# Step 2: Send survey (simulated in DEMO_MODE, sent via Twilio in LIVE mode)
curl -X POST http://127.0.0.1:8000/api/v1/health-checks/send/LOAN-XXXXXXXXXX

# Step 3: Record borrower free-text response
curl -X POST http://127.0.0.1:8000/api/v1/health-checks/respond \
  -H "Content-Type: application/json" \
  -d '{"loan_id":"LOAN-XXXXXXXXXX","message":"FALLING, MISSED, NO"}'

# Step 4: Check mentor intervention alerts
curl http://127.0.0.1:8000/api/v1/alerts
```

---

## 🔑 API Keys Specification

Here is the exact breakdown of all API keys used, whether they are strictly required or optional, and where to obtain them:

| Service / API | Variable Name | Required? | Purpose | Where to Obtain |
|---|---|---|---|---|
| **Twilio WhatsApp API** | `TWILIO_ACCOUNT_SID`<br>`TWILIO_AUTH_TOKEN`<br>`TWILIO_WHATSAPP_FROM` | **Optional**<br>*(Only if `DEMO_MODE=false`)* | Sends real WhatsApp health check messages to borrowers' phones via Twilio Sandbox. Default is `DEMO_MODE=true` which requires **zero keys**. | [Twilio Console](https://www.twilio.com/try-twilio) → Messaging → Try it out → WhatsApp Sandbox |
| **OpenStreetMap (OSM)** | `OVERPASS_BASE_URL` | **None Required** | Public Overpass endpoint (`https://overpass-api.de/api/interpreter`). No key needed for public demo queries. | Free public resource |
| **Private OSM / Overpass Mirror** | `OVERPASS_API_KEY` | **Optional** | Header `X-API-Key` if you deploy an internal Overpass proxy or commercial rate-limited mirror. | Self-hosted or commercial Overpass provider |
| **Google Gemini API** | `GEMINI_API_KEY`<br>`GEMINI_MODEL` | **Optional** | Enriches grounded SWOT analysis and turns condition-by-condition scheme audits into conversational regional language explanations. | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **Bhashini / AI4Bharat (Speech)** | `BHASHINI_API_KEY` | **Future / Optional** | Recommended for multi-lingual Indian speech-to-text / text-to-speech for vernacular WhatsApp voice notes. | [Bhashini Portal](https://bhashini.gov.in) |

---

## 🤖 AI & ML Integration & Models

The Vyaparmitra platform combines **deterministic rule systems** with **generative intelligence**:

### 1. Deterministic Rule & Heuristic Engines (Primary Foundation)
- **Zero Hallucination Principle**: LLMs are strictly **forbidden** from deciding whether an MSME qualifies for a loan or government subsidy. Eligibility is calculated 100% deterministically by `app/services/rules_engine.py` against `schemes.json`.
- **Heuristic Demographic Estimation**: Models spatial population catchment using settlement cluster proxies (`1,100 people / settlement`) bounded by regional density thresholds (`350 people / km²`).
- **Composite Opportunity Index**: Multi-attribute decision scoring combining demand-supply ratios, demographic scale, and unit break-even feasibility into a 0–100 index.

### 2. Generative AI / Large Language Models (Enrichment Layer)
- **Model**: `gemini-1.5-flash` or `gemini-1.5-pro` (via Google GenAI SDK).
- **Function**: Takes structured JSON output from `/api/v1/schemes/explain` or `/api/v1/analytics/swot` and translates it into empathetic, natural-language, localized business guidance.
- **Fail-Safe Operation**: If no `GEMINI_API_KEY` is provided, the system seamlessly falls back to 100% grounded deterministic prose without raising runtime errors.

---

## 📊 Datasets Used & Recommended Sources

### 1. Included Datasets
- **`app/data/schemes.json`**: Structured JSON catalog of government credit schemes (PMEGP, PMFME, MUDRA). Stores criteria including allowed `business_types`, `project_cost_min/max`, `locations` (`Rural`, `Urban`), and `categories`.
- **`app/data/schemes_comparison.yaml`**: Side-by-side comparison matrix across subsidy rates, loan ceilings, eligible activities, and optimal applicant profiles.
- **In-Memory Category Benchmarks**: Benchmark population-per-shop ratios for categories (Dairy: 2,500, Grocery: 800, Salon: 2,200, Pharmacy: 3,500).

### 2. Recommended Production Data Ingestion Sources
To scale Vyaparmitra from demo to national production:
1. **WorldPop Rasters (100m Population Density)**: High-resolution population maps for India to replace settlement heuristics with spatial pixel intersections.
2. **OpenStreetMap India Overpass / Geofabrik**: Regional `.pbf` extracts to run an offline local PostGIS spatial database for ultra-fast sub-millisecond queries.
3. **Data.gov.in (Open Government Data - OGD)**:
   - District-wise MSME registration counts (Udyam Portal data).
   - PM SVANidhi, PMEGP, and Stand-Up India sanction datasets.
4. **Census of India / SECC Village Directories**: Village-level demographic amenities and household economic proxies.

---

## 🔍 Missing Features & Technical Gaps

Based on the blueprint (`Documentation.pdf`) and hackathon scope, here are the identified gaps and areas to build out:

1. **PostGIS Spatial Database Integration**: Currently, spatial queries hit the public Overpass API or use fallback caching. Setting up a local PostgreSQL + PostGIS container would eliminate reliance on external network calls.
2. **Dynamic Location Classification (Urban / Semi-Urban / Rural)**: Currently, the location type is passed in the request body. The geo-engine should automatically classify coordinates into Rural/Semi-Urban/Urban based on settlement density nodes.
3. **WhatsApp Webhook Receiver**: Currently, survey responses are recorded via `POST /api/v1/health-checks/respond`. A live Twilio Inbound Webhook endpoint (`POST /api/v1/health-checks/webhook`) should be exposed to accept incoming WhatsApp webhook payloads directly from Twilio.
4. **Interactive Vernacular Voice AI**: Adding voice note ingestion (WhatsApp audio message -> Bhashini / Whisper STT -> Vyaparmitra Parser -> Bhashini TTS reply) so non-literate rural entrepreneurs can speak their survey responses.
5. **Credit Bureau / Account Aggregator (AA) Stub**: Integrating simulated Sahamati / GSTN Cash Flow invoices for deeper underwriting insights.

---

## 🗺 Roadmap & Next Steps

- [x] **Phase 1: Microservice Consolidation** *(Completed)*
  - Unified Geo, Competitor, Break-even, Schemes, and WhatsApp Health Checks into `Vyaparmitra`.
  - Built comprehensive test suite (16 tests passed).
- [ ] **Phase 2: Live Inbound Webhook & Vernacular Voice**
  - Implement `/api/v1/health-checks/webhook` to receive incoming WhatsApp messages directly from Twilio Sandbox.
  - Add Hindi/Marathi speech processing using Bhashini or Google Cloud Speech-to-Text.
- [ ] **Phase 3: Visual GIS Dashboard Integration**
  - Connect React + Leaflet frontend to visualize competitor pins, demographic heatmaps, and break-even recovery curves.
- [ ] **Phase 4: Multi-Tenant Lender Portal**
  - Add authentication (JWT) for bank loan officers and mentors to track unresolved alerts and schedule field visits.

---

## 🚀 Git & GitHub Pushing Instructions

The `Vyaparmitra` directory is structured, self-contained, and ready to be pushed to GitHub as a standalone repository or monorepo subfolder.

Follow these steps from your terminal:

```bash
# 1. Navigate into the Vyaparmitra directory
cd c:\Users\ADMIN\Downloads\Downloads\Vyaparmitra

# 2. Initialize a git repository (if not already initialized)
git init

# 3. Add all files to staging
git add .

# 4. Create initial commit
git commit -m "feat: Initial commit of Vyaparmitra unified MSME advisory backend"

# 5. Link to your GitHub remote repository (replace with your repo URL)
git branch -M main
git remote add origin https://github.com/<your-username>/Vyaparmitra.git

# 6. Push to GitHub
git push -u origin main
```

*(Note: Sensitive files like `.env`, `*.db`, and virtual environments `.venv/` are already automatically excluded by the bundled `.gitignore`.)*

---

## 📄 License & Disclaimer
This project is built for demonstration and hackathon evaluation purposes. Government scheme criteria, eligibility rules, and demographic estimations are representative and subject to official departmental guidelines and lender verification.
