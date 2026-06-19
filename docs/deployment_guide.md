# Banking Customer 360 — Deployment Guide

## Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| Python | 3.9+ | https://python.org |
| pip | latest | bundled with Python |
| Jupyter | latest | `pip install jupyter` |
| Git | any | https://git-scm.com |

---

## Step 1 — Install Dependencies

```powershell
cd "c:\Users\ABHINAV\OneDrive\Documents\banking 360"
pip install pandas numpy scikit-learn matplotlib seaborn flask flask-cors jupyter nbconvert
```

---

## Step 2 — Run the Pipeline (in order)

```powershell
# 1. Enrich raw user data → raw_customer_360.csv
python scripts/process_raw_data.py

# 2. Build & execute Jupyter notebook with plots
python scripts/build_and_execute_notebook.py

# 3. Export data for web dashboard
python scripts/build_dashboard_data.py

# 4. Customer RFM segmentation + K-Means clustering
python scripts/segmentation.py

# 5. Churn prediction model (Random Forest)
python scripts/churn_prediction.py

# 6. Validate all outputs
python scripts/validate_pipeline.py
```

---

## Step 3 — Open the Dashboard

### Option A: Direct File (No Server Needed)
Double-click `dashboard/index.html` in File Explorer — opens in your default browser.

### Option B: Python HTTP Server (Recommended)
```powershell
cd "c:\Users\ABHINAV\OneDrive\Documents\banking 360\dashboard"
python -m http.server 8080
# Open: http://localhost:8080
```

---

## Step 4 — Open the Jupyter Notebook

```powershell
cd "c:\Users\ABHINAV\OneDrive\Documents\banking 360"
jupyter notebook notebooks/banking_customer_360_analysis.ipynb
```

---

## Step 5 — Run the Flask REST API

```powershell
pip install flask flask-cors
cd "c:\Users\ABHINAV\OneDrive\Documents\banking 360"
python backend/app.py
```

API available at: **http://127.0.0.1:5000**

### Test Endpoints
```powershell
# KPI Summary
curl http://127.0.0.1:5000/api/kpis

# All customers (page 1)
curl http://127.0.0.1:5000/api/customers

# Single customer
curl http://127.0.0.1:5000/api/customer/CUST0001

# Segments
curl http://127.0.0.1:5000/api/segments

# High risk churn customers
curl "http://127.0.0.1:5000/api/churn-risk?tier=High Risk"

# Cities
curl http://127.0.0.1:5000/api/cities
```

---

## Step 6 — Power BI Setup

1. Open **Power BI Desktop**
2. **Home → Get Data → Text/CSV**
3. Import in this order:
   - `data/raw_customer_360.csv`
   - `data/customer_segments.csv`
   - `data/churn_predictions.csv`
4. **Model View** → Create relationships on `customer_id`
5. Add DAX measures from `powerbi/powerbi_layout.md`
6. Build 5 pages per the layout guide

---

## Step 7 — SQL Setup (Optional)

```sql
-- Run schema first
psql -U postgres -d banking360 -f sql/schema.sql

-- Then run analytics queries
psql -U postgres -d banking360 -f sql/analytics_queries.sql
```

> For MySQL: replace `SERIAL` with `AUTO_INCREMENT`, `DATE_TRUNC` with `DATE_FORMAT`.

---

## Output Files Reference

| File | Description |
|------|-------------|
| `data/raw_customer_360.csv` | Enriched 614-row dataset, 27 columns |
| `data/customer_segments.csv` | RFM scores + cluster labels |
| `data/churn_predictions.csv` | Churn probability per customer |
| `dashboard/data.js` | Static JSON for web dashboard |
| `reports/churn_model_metrics.txt` | Model accuracy, F1, ROC-AUC |
| `notebooks/banking_customer_360_analysis.ipynb` | Full EDA with inline plots |

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError: sklearn` | `pip install scikit-learn` |
| `ModuleNotFoundError: flask_cors` | `pip install flask-cors` |
| Dashboard shows no data | Re-run `build_dashboard_data.py` |
| Notebook fails on KeyError | Re-run `process_raw_data.py` first |
| Port 5000 in use | `python backend/app.py` uses port 5000; change to 5001 if needed |
