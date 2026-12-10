# MF Analyzer

AI-Powered Mutual Fund Portfolio Intelligence and Performance Analysis System

MF Analyzer is a full-stack mutual fund analytics application for:

- ingesting AMC fact-sheet PDFs;
- storing holdings in a standardized 13-column SQLite dataset;
- comparing 2 to 4 schemes;
- calculating portfolio overlap and concentration;
- detecting month-over-month rebalancing;
- retrieving or synthesizing NAV histories;
- calculating return and risk metrics; and
- answering database-grounded mutual fund questions through a guardrailed chatbot.

The primary application uses **React + Vite** for the frontend and **FastAPI** for the backend. A separate Streamlit application and a set of top-level Python modules are also included as a legacy or alternative interface.

---

## Table of Contents

1. [Key Features](#key-features)
2. [Technology Stack](#technology-stack)
3. [System Architecture](#system-architecture)
4. [Project Structure](#project-structure)
5. [Backend Modules](#backend-modules)
6. [Frontend Modules](#frontend-modules)
7. [Database Schema](#database-schema)
8. [Analytics and Formulas](#analytics-and-formulas)
9. [API Reference](#api-reference)
10. [Prerequisites](#prerequisites)
11. [Installation](#installation)
12. [Running the Application](#running-the-application)
13. [Optional Gemini Configuration](#optional-gemini-configuration)
14. [Testing](#testing)
15. [Production Considerations](#production-considerations)
16. [Troubleshooting](#troubleshooting)

---

## Key Features

### Portfolio Explorer

- scheme and reporting-period selection;
- total holdings and equity/cash exposure;
- Top 5 and Top 10 concentration;
- HHI concentration index;
- active sector count;
- asset-allocation breakdown;
- sector-allocation breakdown; and
- detailed holdings table.

### Fund Comparison

- side-by-side comparison of 2 to 4 mutual fund schemes;
- asset and sector allocation comparison;
- scheme-level concentration metrics; and
- NxN pairwise overlap matrix.

### Overlap Detection

The overlap engine matches holdings by validated 12-character ISIN where possible, with normalized company names as a fallback.

- overlap percentage using `sum(min(weight_a, weight_b))`;
- weighted Jaccard similarity;
- holdings Jaccard similarity;
- common holdings;
- unique holdings for each fund; and
- sector-wise overlap contribution.

### Rebalancing Detection

Compares two reporting periods and categorizes holdings as:

- `NEW ENTRY`
- `EXITED`
- `INCREASED`
- `DECREASED`
- `UNCHANGED`

It also reports net sector shifts in percentage points.

### NAV and Risk Analytics

- live NAV retrieval from `api.mfapi.in` for mapped AMFI scheme codes;
- deterministic synthetic NAV fallback when live data is unavailable;
- 1-month, 3-month, 6-month and 1-year trailing returns;
- 3-year CAGR;
- annualized volatility;
- Sharpe ratio;
- Sortino ratio;
- Calmar ratio;
- maximum drawdown; and
- normalized NAV growth index (base = 100).

### Fact-Sheet Ingestion

- PDF upload through a browser drag-and-drop interface;
- optional page selection;
- local extraction with `pdfplumber`, PyMuPDF or `pypdf`;
- optional Google Gemini 2.5 Flash extraction;
- extraction of one or multiple complete scheme tables;
- 80% to 105% NAV weight validation;
- rejection of partial or implausible portfolio tables, with guidance to use the complete portfolio disclosure; and
- automatic replacement of existing scheme/date records.

### Guardrailed AI Assistant

- database-grounded answers;
- exact stock names, weights and reporting dates;
- local deterministic fallback engine;
- optional Gemini API integration; and
- fixed decline response for queries outside the supported mutual-fund domain.

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend framework | React 18 | Interactive single-page dashboard |
| Frontend build tool | Vite 6 | Development server and production bundling |
| Frontend icons | Lucide React | Interface icons |
| Backend framework | FastAPI | REST API, validation and OpenAPI documentation |
| Backend server | Uvicorn | ASGI application server |
| Data processing | pandas | DataFrames, grouping, merging and CSV generation |
| Numerical processing | NumPy | Synthetic NAV and statistical calculations |
| Database | SQLite | Local persistent 13-column portfolio storage |
| PDF extraction | pdfplumber | Table and text extraction |
| PDF extraction fallback | PyMuPDF / `fitz` | PDF text and page access |
| PDF extraction fallback | pypdf | Text extraction fallback |
| AI PDF/chat | Google GenAI SDK, Gemini 2.5 Flash | Optional multimodal extraction and richer answers |
| HTTP/API calls | Requests | NAV retrieval from mfapi.in |
| Request validation | Pydantic | API request and extraction schemas |
| Testing | pytest | Backend, analytics and chatbot tests |
| Alternative UI | Streamlit | Legacy desktop-style dashboard |
| Alternative charts | Plotly | Optional Streamlit charts |
| Runtime platform | Windows PowerShell / Batch | Launch scripts and local development |

### Core Python Modules

The backend packages rely on the following Python libraries:

- `fastapi`
- `uvicorn`
- `pandas`
- `numpy`
- `requests`
- `python-multipart`
- `pydantic`
- `pdfplumber`
- `PyMuPDF`
- `pypdf`
- `google-genai` (optional)
- `pytest`

---

## System Architecture

```text
Browser
  |
  | React/Vite (localhost:5173)
  v
Vite proxy /api -> http://127.0.0.1:8000
  |
  v
FastAPI REST API (backend/main.py)
  |-- database.py       -> SQLite mf_data.db
  |-- extractor.py      -> PDF/table/Gemini extraction
  |-- analytics.py      -> overlap/change/performance formulas
  |-- chatbot.py        -> guardrails/context-grounded answers
  |-- sample_data.py    -> benchmark portfolio seeding
  |
  v
SQLite portfolio_export table
```

For NAV analytics, the backend first attempts `https://api.mfapi.in/mf/{AMFI_SCHEME_CODE}`. If the network call or mapped scheme is unavailable, it generates a deterministic synthetic series for the UI.

---

## Project Structure

```text
mf_analyzer/
|-- README.md
|-- PROJECT_REPORT.md
|-- mf_data.db                    # SQLite database
|-- app.py                        # Legacy Streamlit application
|-- ai_assistant.py               # Legacy Streamlit AI helpers
|-- analytics.py                  # Legacy analytics implementation
|-- database.py                   # Legacy database implementation
|-- evaluator.py                  # Manual versus AI extraction benchmark
|-- extractor.py                  # Legacy fact-sheet extractor
|-- sample_data.py                # Legacy benchmark seeding
|-- run.bat                       # Windows launcher for both services
|-- run.ps1                       # PowerShell launcher implementation
|-- start_backend.bat             # Start only FastAPI
|-- start_frontend.bat            # Start only Vite
|-- backend/
|   |-- main.py                   # FastAPI routes and application lifespan
|   |-- database.py               # SQLite repository and 13-column export
|   |-- extractor.py              # PDF parsing and Gemini extraction
|   |-- analytics.py              # Financial calculations
|   |-- chatbot.py                # Guardrails and grounded chat
|   |-- sample_data.py            # FastAPI benchmark data
|   `-- tests/
|       `-- test_api.py
|-- frontend/
|   |-- package.json
|   |-- vite.config.js
|   `-- src/
|       |-- App.jsx               # Navigation and application shell
|       |-- api.js                # Fetch API client
|       |-- index.css             # Shared UI styling
|       |-- main.jsx              # React entry point
|       `-- components/
|           |-- FactSheetUpload.jsx
|           |-- FundExplorer.jsx
|           |-- CompareSchemes.jsx
|           |-- OverlapDetection.jsx
|           |-- HistoricalChanges.jsx
|           |-- PerformanceCharts.jsx
|           `-- ChatbotWidget.jsx
`-- tests/
    `-- test_mf_analyzer.py        # Legacy unit and integration tests
```

---

## Backend Modules

### `backend/main.py`

The FastAPI application entry point. It initializes the SQLite database, seeds demo data only when no schemes exist, enables CORS, validates JSON request bodies and exposes the REST endpoints.

### `backend/database.py`

The centralized SQLite repository for the primary application.

Responsibilities:

- create the `portfolio_export` table and indexes;
- replace scheme/date records when uploading extracted data;
- retrieve the latest or selected reporting period;
- summarize schemes and available periods;
- clear all stored portfolio data; and
- generate the exact 13-column CSV export.

The database path can be overridden with `MF_DB_PATH`.

### `backend/extractor.py`

PDF ingestion and normalization module.

It:

- validates or parses scheme data;
- detects portfolio date and scheme name;
- recognizes AMC and asset classes;
- extracts complete portfolio tables;
- supports Gemini model/vision extraction;
- falls back to local text/table parsing;
- normalizes ISIN and numeric values; and
- validates total NAV weight between 80% and 105%.

### `backend/analytics.py`

The financial calculations module.

It includes:

- holding-name normalization;
- ISIN-aware overlap matching;
- weighted and holdings Jaccard calculations;
- pairwise overlap matrices;
- monthly change classification;
- sector-shift aggregation;
- HHI and concentration metrics;
- live/synthetic NAV retrieval; and
- NAV return and risk calculations.

### `backend/chatbot.py`

A domain-specific conversational module.

It:

- rejects short or explicitly out-of-domain questions;
- builds a relevant database context;
- identifies a target scheme from the query;
- can call Gemini if a key is configured;
- falls back to deterministic SQLite-backed answers; and
- always cites database values rather than generic investment claims.

### `backend/sample_data.py`

Seed data covering multiple AMCs and reporting periods. It is loaded during backend startup when the database has no scheme records and can be reloaded from the frontend.

---

## Frontend Modules

### `frontend/src/App.jsx`

Owns top-level navigation, backend health status, demo-data reload and CSV download. The application exposes seven tabs:

1. Fund Explorer
2. Cross-Scheme Compare
3. Overlap Detection
4. Rebalancing and Shifts
5. NAV and Risk Analytics
6. AI Assistant
7. Fact-Sheet Ingestion

### `frontend/src/api.js`

Central fetch wrapper for every backend route. Vite proxies `/api` requests to FastAPI, and form uploads are sent as `multipart/form-data`.

### Fund Explorer

Displays KPIs, holding details and allocation visualizations for one scheme and reporting period.

### Compare Schemes

Selects 2 to 4 schemes and compares assets, sectors and pairwise overlap.

### Overlap Detection

Compares two schemes and dates, including common and unique holdings.

### Historical Changes

Compares two reporting periods and displays entry, exit and allocation adjustment results.

### Performance Charts

Compares up to five scheme NAV trajectories and risk metrics using a normalized SVG chart.

### Chatbot Widget

Provides quick prompts, free-text chat and optional Gemini API-key override.

### Fact-Sheet Upload

Supports PDF drag-and-drop, page selection, AI/local extraction and uploaded-holding preview.

---

## Database Schema

The database file is `mf_data.db`. The primary table is `portfolio_export`:

| Column | SQLite Type | Description |
|---|---|---|
| `id` | INTEGER | Primary key |
| `amc_name` | TEXT | AMC or fund house |
| `scheme_name` | TEXT | Mutual fund scheme |
| `portfolio_date` | TEXT | Reporting date |
| `asset_class` | TEXT | Equity, debt, cash or another asset category |
| `company_name` | TEXT | Holding or instrument name |
| `isin` | TEXT | 12-character ISIN or `UNKNOWN` |
| `industry_sector_rating` | TEXT | Sector, industry or rating |
| `quantity` | REAL | Units or shares |
| `market_value_lakhs` | REAL | Market value in INR lakhs |
| `pct_to_nav` | REAL | Holding weight as a percentage of NAV |
| `coupon_pct` | REAL | Coupon percentage for applicable debt instruments |
| `ytm_pct` | REAL | Yield-to-maturity percentage |
| `maturity_date` | TEXT | Debt maturity date |

Indexes are created for `(scheme_name, portfolio_date)` and `amc_name`.

The database-export CSV uses these exact standardized headers:

1. AMC Name
2. Scheme Name
3. Portfolio Date
4. Asset Class
5. Company Name
6. ISIN
7. Industry / Sector / Rating
8. Quantity
9. Market Value (₹ Lakhs)
10. % to NAV
11. Coupon (%)
12. YTM (%)
13. Maturity Date

---

## Analytics and Formulas

### Portfolio Overlap

```text
Overlap = sum(min(weight_A, weight_B))
```

Cash/TREPS instruments are excluded by default and can be optionally included by the API.

### Holdings Jaccard Similarity

```text
Jaccard = common_holdings / union_of_holdings
```

### Weighted Jaccard Similarity

```text
Weighted Jaccard = sum(min(weight_A, weight_B))
                   / sum(max(weight_A, weight_B))
```

### HHI Concentration

```text
HHI = sum(weight_i^2)
```

Only investable/equity holdings are used for the standard HHI and Top 5/Top 10 concentration calculations.

### Historical Change

```text
Change (percentage points) = current_weight - previous_weight
```

The threshold is 0.05 percentage points; smaller movements are classified as unchanged.

### NAV Daily Return

```text
Daily return = (NAV_today / NAV_previous) - 1
```

### Annualized Volatility

```text
Volatility = daily_return_standard_deviation * sqrt(252)
```

### Sharpe Ratio

```text
Sharpe = (portfolio_or_CAGR_return - risk_free_rate) / annualized_volatility
```

The default risk-free rate is 6.5%.

### Sortino Ratio

The downside deviation is computed from negative NAV daily returns.

### Maximum Drawdown

```text
Drawdown = (NAV - running_peak) / running_peak
Maximum Drawdown = minimum drawdown
```

### Calmar Ratio

```text
Calmar = absolute(CAGR or 1-year return) / absolute(maximum drawdown)
```

---

## API Reference

Base URL:

```text
http://127.0.0.1:8000
```

Interactive documentation:

```text
http://127.0.0.1:8000/docs
```

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Backend health check |
| `POST` | `/api/seed` | Reload benchmark data |
| `GET` | `/api/schemes` | List AMC, scheme and reporting-period summaries |
| `GET` | `/api/portfolio?scheme_name=&date=` | Portfolio, allocation and metrics |
| `POST` | `/api/overlap` | Portfolio overlap analysis |
| `POST` | `/api/compare` | 2-to-4 scheme comparison |
| `POST` | `/api/changes` | Monthly rebalancing analysis |
| `GET` | `/api/performance?scheme_names=` | NAV history and risk metrics |
| `POST` | `/api/extract` | Upload fact-sheet PDF |
| `GET` | `/api/export-csv` | Download 13-column CSV |
| `POST` | `/api/chat` | Guardrailed database-grounded chat |

### Example: Overlap

```json
{
  "fund_a": "HDFC Top 100 Fund",
  "date_a": "31-08-2026",
  "fund_b": "ICICI Prudential Bluechip Fund",
  "date_b": "31-08-2026",
  "include_cash": false
}
```

### Example: Compare

```json
{
  "schemes": [
    {"scheme_name": "HDFC Top 100 Fund", "date": "31-08-2026"},
    {"scheme_name": "ICICI Prudential Bluechip Fund", "date": "31-08-2026"},
    {"scheme_name": "Parag Parikh Flexi Cap Fund", "date": "31-08-2026"}
  ]
}
```

### Example: Historical Changes

```json
{
  "scheme_name": "HDFC Top 100 Fund",
  "prev_date": "31-07-2026",
  "curr_date": "31-08-2026"
}
```

### Example: Chat

```json
{
  "query": "What are the top 5 holdings in HDFC Top 100 Fund?",
  "api_key": null
}
```

---

## Prerequisites

### Windows

- Windows 10 or 11;
- Python 3.10 or newer;
- Node.js 18 or newer;
- npm;
- PowerShell;
- internet access for live NAV and optional Gemini features.

### Recommended Python Packages

```text
fastapi
uvicorn
pandas
numpy
requests
python-multipart
pydantic
pdfplumber
PyMuPDF
pypdf
pytest
httpx
google-genai
```

No `requirements.txt` is currently included. Install the required packages explicitly or create one before deployment.

---

## Installation

Open PowerShell in the project directory.

### 1. Create a Python Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If script execution is blocked:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 2. Install Backend Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install fastapi "uvicorn[standard]" pandas numpy requests python-multipart pydantic pdfplumber PyMuPDF pypdf pytest httpx google-genai
```

### 3. Install Frontend Dependencies

```powershell
cd frontend
npm install
cd ..
```

---

## Running the Application

### Recommended Windows Launcher

From the project root:

```powershell
.\run.bat
```

The launcher starts:

- FastAPI: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- React: `http://localhost:5173`

It also opens the React interface in the default browser.

### Start Services Separately

Backend:

```powershell
.\start_backend.bat
```

Frontend:

```powershell
.\start_frontend.bat
```

### Direct Commands

Backend:

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Frontend:

```powershell
cd frontend
npm.cmd run dev
```

The Vite server proxies `/api` to port `8000`.

### Run the Legacy Streamlit Interface

```powershell
python -m pip install streamlit plotly
python -m streamlit run app.py
```

Streamlit runs on the port reported in the terminal, commonly `http://localhost:8501`.

---

## Optional Gemini Configuration

Gemini is optional for both extraction and chat. The application falls back to local parsing and database-grounded answers when no key is available.

Set a process environment variable:

```powershell
$env:GEMINI_API_KEY="your-api-key"
```

Alternatively, enter the key in the frontend:

- the top-bar key applies to chat;
- the Fact-Sheet Ingestion page has a separate extraction key; and
- the AI Assistant widget accepts a local key override.

Do not commit API keys to source control or to `mf_data.db`.

---

## Testing

Run the backend tests:

```powershell
python -m pytest backend/tests/test_api.py -v
```

Run the legacy test suite:

```powershell
python -m pytest tests/test_mf_analyzer.py -v
```

Run the complete configured suite:

```powershell
python -m pytest tests/test_mf_analyzer.py backend/tests/test_api.py -v
```

Build the frontend:

```powershell
npm.cmd --prefix frontend run build
```

The test suites cover:

- FastAPI health and portfolio routes;
- overlap mathematics;
- pairwise matrices;
- rebalancing categories;
- NAV performance metrics;
- 13-column CSV export;
- PDF validation;
- PDF multi-scheme parsing;
- chatbot guardrails; and
- legacy database and evaluator behavior.

---

## Production Considerations

This repository is designed primarily for local and academic use.

Before deploying publicly:

- restrict CORS instead of using `allow_origins=["*"]`;
- add authentication and authorization;
- move secrets to a server-side secret manager;
- replace SQLite with PostgreSQL if concurrent writes are needed;
- configure HTTPS and a reverse proxy;
- add persistent file-size and PDF-page limits;
- add rate limits to chat and extraction endpoints;
- restrict Gemini key use to the backend;
- do not expose generated API keys in the browser;
- add structured logging and request tracing;
- configure backups for `mf_data.db`;
- replace synthetic NAV fallback with a documented market-data vendor in production;
- add a pinned dependency lock file or `requirements.txt`; and
- run the frontend build and serve static assets through a production web server.

---

## Troubleshooting

### Backend does not start

Verify that required packages are available:

```powershell
python -c "import fastapi, uvicorn, pandas, numpy, requests, multipart"
```

Install missing packages, then run:

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### Frontend cannot reach the backend

- confirm FastAPI is running on port `8000`;
- open `http://127.0.0.1:8000/api/health`;
- confirm `frontend/vite.config.js` proxies `/api` to port `8000`; and
- retry after restarting Vite.

### No schemes appear

The FastAPI lifespan seeds demo data when the database is empty. Use:

```text
POST /api/seed
```

or click **Reload Demo Portfolios** in the React interface.

### PDF extraction returns no holdings

Try:

- selecting the exact portfolio-table pages;
- using the correct 1-based page numbers, such as `14,15,16`;
- checking that the PDF is text-based or extractable;
- uploading a PDF with a visible portfolio table; and
- providing a Gemini API key for AI fallback.

### PDF weight validation fails

Complete portfolio tables usually need a sum in the 80% to 105% NAV range. Partial extracts are deliberately rejected or reported as incomplete to prevent invalid database writes.

### NAV performance uses fallback data

If live API access is unavailable or an unknown scheme has no AMFI code mapping, the backend uses a deterministic synthetic NAV series. This fallback is intended for development, demos and offline testing, not as investment advice.

---

## Academic Context

- Project: AI-Powered Mutual Fund Portfolio Intelligence and Performance Analysis System
- Institution: Vishwakarma Institute of Technology, Pune
- Department: Artificial Intelligence and Data Science
- Academic Year: 2026–27
- Project Group: `TY_C_15`
- Guide: Prof. Ganesh Shankar Ubale

See [PROJECT_REPORT.md](PROJECT_REPORT.md) for the academic project report and [mf_data.db](mf_data.db) for the local SQLite sample database.
