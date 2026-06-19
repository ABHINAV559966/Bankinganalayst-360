# 🏦 Banking Customer 360 — Data Analytics Project

> **Domain**: Banking & Financial Services  
> **Type**: End-to-End Data Analytics + ML + Interactive Dashboard  
> **Dataset**: 599 real customers, enriched to 27 analytical columns

---

## 📋 Project Overview

This project consolidates fragmented banking customer data into a unified **Customer 360** view, enabling:
- 📊 **Exploratory Data Analysis** — demographics, balance distribution, transaction trends
- 🎯 **Customer Segmentation** — RFM scoring + K-Means (Premium / Active / At-Risk / Dormant)
- 🤖 **Churn Prediction** — Random Forest classifier with risk tier labeling
- 🖥️ **Interactive Dashboard** — glassmorphic web UI with Chart.js visualizations
- 🔌 **REST API** — Flask backend serving 7 analytical endpoints
- 📈 **Power BI** — 5-page executive dashboard with DAX measures
- 🗄️ **SQL** — Full star schema + 15 analytics queries

---

## 📁 Project Structure

```
banking 360/
├── README.md
├── data/
│   ├── user_provided_raw.csv          # Original 599-customer dataset
│   ├── raw_customer_360.csv           # Enriched 614-row dataset (27 cols)
│   ├── customer_segments.csv          # RFM + K-Means output
│   └── churn_predictions.csv          # RF churn probability scores
├── notebooks/
│   └── banking_customer_360_analysis.ipynb
├── scripts/
│   ├── process_raw_data.py            # Data enrichment
│   ├── segmentation.py                # RFM + K-Means clustering
│   ├── churn_prediction.py            # Churn prediction model
│   ├── build_and_execute_notebook.py  # Notebook compiler
│   ├── build_dashboard_data.py        # Dashboard data export
│   └── validate_pipeline.py           # QA validation
├── dashboard/
│   ├── index.html                     # Interactive web dashboard
│   └── data.js                        # Static data feed
├── backend/
│   └── app.py                         # Flask REST API (7 endpoints)
├── sql/
│   ├── schema.sql                     # Star schema DDL
│   └── analytics_queries.sql          # 15 business queries
├── powerbi/
│   └── powerbi_layout.md              # 5 pages + DAX measures
├── reports/
│   ├── executive_summary_report.md
│   └── churn_model_metrics.txt
├── plots/                             # Seaborn chart exports
└── docs/
    ├── architecture.md                # Full data flow diagram
    └── deployment_guide.md            # Setup & run instructions
```

---

## 🚀 Quick Start

```powershell
# Install dependencies
pip install pandas numpy scikit-learn matplotlib seaborn flask flask-cors jupyter nbconvert

# Run full pipeline
python scripts/process_raw_data.py
python scripts/build_and_execute_notebook.py
python scripts/build_dashboard_data.py
python scripts/segmentation.py
python scripts/churn_prediction.py

# Open dashboard
start dashboard/index.html

# Start Flask API
python backend/app.py
```

---

## 📊 Analytics Modules

### 1. Data Enrichment (`scripts/process_raw_data.py`)
- Converts 19 raw columns → 27 enriched analytical columns
- Synthesizes: `credit_score`, `savings_balance`, `loan_balance`, `credit_card_balance`
- Adds dirty/null values for realistic data cleaning in notebook

### 2. Jupyter EDA (`notebooks/banking_customer_360_analysis.ipynb`)
- 7-step cleaning and analysis pipeline
- Inline Seaborn plots: distributions, correlations, city-wise trends

### 3. Segmentation (`scripts/segmentation.py`)
| Segment | Description |
|---------|-------------|
| Premium | High RFM score — top-value customers |
| Active | Moderate engagement, growth potential |
| At-Risk | Declining activity, needs retention |
| Dormant | No recent transactions, churn-prone |

### 4. Churn Prediction (`scripts/churn_prediction.py`)
- **Model**: Random Forest (200 estimators, class_weight=balanced)
- **Features**: 21 features including recency, frequency, credit score, tenure
- **Output**: `churn_probability` (0–1) + `churn_risk_tier` (High/Medium/Low)
- **Metrics**: See `reports/churn_model_metrics.txt`

### 5. Web Dashboard (`dashboard/index.html`)
- Glassmorphic premium UI with Chart.js
- KPI summary cards, segment filters, city drilldown
- Customer 360 lookup modal by name or ID

### 6. Flask REST API (`backend/app.py`)
| Endpoint | Description |
|----------|-------------|
| `GET /api/kpis` | Summary KPIs (AUM, avg balance, churn %) |
| `GET /api/customers` | Paginated customer list with filters |
| `GET /api/customer/<id>` | Full customer detail with segment & churn |
| `GET /api/segments` | Segment & cluster distribution |
| `GET /api/churn-risk` | Top churn-risk customers by tier |
| `GET /api/cities` | City-wise AUM and customer stats |
| `GET /api/products` | Product adoption summary |

### 7. SQL (`sql/`)
- Star schema: `dim_customer`, `fact_accounts`, `fact_transactions`, `fact_complaints`
- 15 analytics queries: top customers, churn cohort, AUM by city, product cross-sell, complaint resolution

### 8. Power BI (`powerbi/powerbi_layout.md`)
- 5 pages: Executive Summary, Segmentation, Transactions, Churn Risk, Complaint Tracker
- Full DAX measures for all KPI cards

---

## 🏗️ Architecture
See [`docs/architecture.md`](docs/architecture.md) for the full data flow diagram.

## 🚢 Deployment
See [`docs/deployment_guide.md`](docs/deployment_guide.md) for step-by-step setup.

---

## 📌 Key Metrics (from enriched dataset)
| KPI | Value |
|-----|-------|
| Total Customers | 599 |
| Avg Total Balance | ₹1,03,277 |
| Avg Credit Score | 680.8 |
| Total Loan Book | ₹3.26 Cr |
| Total Complaints | 312 |

---

*Banking Customer 360 — Data Analyst Project*
