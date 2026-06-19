# Banking Customer 360 — Project Architecture

## Overview
A complete end-to-end data analytics platform that consolidates fragmented banking customer data into a unified Customer 360 view, enabling segmentation, churn prediction, and executive reporting.

---

## Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       DATA SOURCES                              │
│  user_provided_raw.csv  (599 customers, 19 fields)              │
└───────────────────────────────┬─────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                   DATA ENRICHMENT LAYER                         │
│  scripts/process_raw_data.py                                    │
│  • Splits total_balance → savings_balance + current_balance     │
│  • Generates loan_balance, credit_card_balance                  │
│  • Synthesizes credit_score (with ~5% nulls)                    │
│  • Adds complaint_resolved, interaction_issue_type              │
│  • Injects mixed-format last_transaction_date                   │
│  • Injects 15 duplicate rows for data quality testing           │
│  OUTPUT: data/raw_customer_360.csv (614 rows, 27 columns)       │
└───────────────────────────────┬─────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                   JUPYTER NOTEBOOK (EDA)                        │
│  notebooks/banking_customer_360_analysis.ipynb                  │
│  Step 1: Data Loading & Inspection                              │
│  Step 2: Data Cleaning (nulls, types, duplicates, currency)     │
│  Step 3: EDA — Demographics, Balance Distribution, Tenure       │
│  Step 4: Transaction Analysis                                   │
│  Step 5: Complaint & Interaction Analysis                       │
│  Step 6: Correlation Heatmap                                    │
│  Step 7: Insights & Summary                                     │
│  OUTPUT: Inline Seaborn/Matplotlib plots embedded in notebook   │
└──────────┬────────────────────────────┬────────────────────────-┘
           │                            │
           ▼                            ▼
┌──────────────────────┐    ┌───────────────────────────┐
│   SEGMENTATION       │    │   CHURN PREDICTION        │
│   scripts/           │    │   scripts/                │
│   segmentation.py    │    │   churn_prediction.py     │
│                      │    │                           │
│  • RFM Scoring       │    │  • Feature Engineering    │
│  • K-Means (k=4)     │    │  • Random Forest (200 est)│
│  • Segment Labels:   │    │  • Churn Probability      │
│    Premium / Active  │    │  • Risk Tiers:            │
│    At-Risk / Dormant │    │    High / Med / Low       │
│                      │    │                           │
│  OUT: customer_       │    │  OUT: churn_predictions   │
│       segments.csv   │    │       .csv                │
│                      │    │  OUT: churn_model_         │
│                      │    │       metrics.txt         │
└──────────┬───────────┘    └──────────┬────────────────┘
           │                           │
           └─────────────┬─────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   DASHBOARD DATA EXPORT                         │
│  scripts/build_dashboard_data.py                                │
│  • Merges cleaned CSV into JS-compatible JSON array             │
│  OUTPUT: dashboard/data.js (494 KB static data feed)           │
└───────────────────────────────┬─────────────────────────────────┘
                                │
               ┌────────────────┼────────────────┐
               ▼                ▼                ▼
┌─────────────────┐  ┌──────────────────┐  ┌───────────────────┐
│  WEB DASHBOARD  │  │   FLASK REST API │  │   POWER BI        │
│  dashboard/     │  │   backend/app.py │  │   powerbi/        │
│  index.html     │  │                  │  │   powerbi_layout  │
│                 │  │  7 REST endpoints│  │   .md             │
│  Chart.js KPIs  │  │  /api/kpis       │  │                   │
│  Customer Lookup│  │  /api/customers  │  │  5 Pages:         │
│  Segment Filter │  │  /api/segments   │  │  Executive KPIs   │
│  Complaint View │  │  /api/churn-risk │  │  Segmentation     │
│                 │  │  /api/cities     │  │  Transactions     │
│                 │  │  /api/products   │  │  Churn Risk       │
└─────────────────┘  └──────────────────┘  │  Complaints       │
                                           └───────────────────┘
```

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Data Ingestion | Python / Pandas | Load & enrich raw CSV |
| Data Analysis | Jupyter Notebook | EDA & visualizations |
| Segmentation | scikit-learn KMeans | Customer clustering |
| Churn Model | scikit-learn RF | Churn probability scoring |
| Dashboard | HTML + Chart.js | Interactive web UI |
| Backend API | Flask + Flask-CORS | REST API endpoints |
| Database | SQL (PostgreSQL/MySQL) | Production schema |
| BI Reporting | Power BI Desktop | Executive dashboards |
| Charts | Seaborn + Matplotlib | Notebook plots |

---

## Folder Structure

```
banking 360/
├── README.md                        # Project guide
├── data/
│   ├── user_provided_raw.csv        # Original user dataset (599 rows)
│   ├── raw_customer_360.csv         # Enriched dataset (614 rows, 27 cols)
│   ├── customer_segments.csv        # RFM + cluster output
│   └── churn_predictions.csv        # Churn probability scores
├── notebooks/
│   └── banking_customer_360_analysis.ipynb
├── scripts/
│   ├── process_raw_data.py          # Data enrichment
│   ├── segmentation.py              # RFM + K-Means
│   ├── churn_prediction.py          # RF churn model
│   ├── build_and_execute_notebook.py
│   ├── build_dashboard_data.py      # Export data.js
│   └── validate_pipeline.py         # QA checks
├── dashboard/
│   ├── index.html                   # SPA web dashboard
│   └── data.js                      # Static JSON data feed
├── backend/
│   └── app.py                       # Flask REST API
├── sql/
│   ├── schema.sql                   # DDL — tables & indexes
│   └── analytics_queries.sql        # 15 business queries
├── powerbi/
│   └── powerbi_layout.md            # Pages, visuals & DAX
├── reports/
│   ├── executive_summary_report.md
│   └── churn_model_metrics.txt
├── plots/                           # Seaborn chart exports
└── docs/
    ├── architecture.md              # This file
    └── deployment_guide.md
```

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| Static `data.js` instead of live DB | Enables offline dashboard use without server setup |
| Rule-based churn label | No labeled training data available; proxy rules reflect real banking churn signals |
| K-Means k=4 clusters | Matches 4 business segment categories used by retail banks |
| Flask + CORS | Allows dashboard to call API from file:// protocol during dev |
| 15 duplicate rows injected | Tests notebook duplicate-removal cleaning step |
