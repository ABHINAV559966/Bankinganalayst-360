# Power BI Dashboard — Banking Customer 360
## Layout & DAX Measures Reference

---

## Page 1: Executive Summary

### Visuals
| Visual | Type | Fields |
|--------|------|--------|
| Total Customers | Card KPI | COUNT(customer_id) |
| Total AUM | Card KPI | SUM(total_balance) |
| Avg Credit Score | Card KPI | AVERAGE(credit_score) |
| Churn Risk % | Card KPI | % customers High Risk |
| AUM by City | Filled Map | city, SUM(total_balance) |
| Gender Split | Donut Chart | gender, COUNT |
| Product Distribution | Stacked Bar | product_types_count |

### DAX Measures
```dax
Total Customers = COUNTROWS(dim_customer)

Total AUM = SUM(fact_accounts[total_balance])

Avg Credit Score = AVERAGE(dim_customer[credit_score])

High Risk Churn % =
DIVIDE(
    CALCULATE(COUNTROWS(dim_customer), dim_customer[churn_risk_tier] = "High Risk"),
    COUNTROWS(dim_customer),
    0
) * 100

Avg Balance = AVERAGE(fact_accounts[total_balance])

Total Loan Exposure = SUM(fact_accounts[loan_balance])
```

---

## Page 2: Customer Segmentation

### Visuals
| Visual | Type | Fields |
|--------|------|--------|
| Segment Distribution | Donut Chart | segment, COUNT |
| K-Means Clusters | Scatter Plot | monetary vs recency_days, colored by cluster_label |
| RFM Score Histogram | Bar Chart | rfm_score bins |
| Segment Avg Balance | Clustered Bar | segment, AVG(total_balance) |
| Top 10 Cities by Segment | Stacked Bar | city, segment, COUNT |
| Premium Customers Table | Table | name, city, rfm_score, total_balance |

### DAX Measures
```dax
Premium Customers =
CALCULATE(COUNTROWS(dim_customer), dim_customer[segment] = "Premium")

Dormant Customers =
CALCULATE(COUNTROWS(dim_customer), dim_customer[segment] = "Dormant")

Avg RFM Score = AVERAGE(customer_segments[rfm_score])

High Value Cluster Count =
CALCULATE(COUNTROWS(customer_segments), customer_segments[cluster_label] = "High-Value")
```

---

## Page 3: Transaction Analytics

### Visuals
| Visual | Type | Fields |
|--------|------|--------|
| Monthly Txn Volume | Line Chart | txn_month, SUM(txn_amount) |
| Avg Ticket Size | Card KPI | AVERAGE(avg_txn_amount) |
| Txn Count by City | Bar Chart | city, num_transactions |
| Total Txn Amount | Card KPI | SUM(total_txn_amount) |
| Txn Frequency Histogram | Bar | num_transactions_last_6months |
| Active vs Dormant | Pie | customers with txn > 0 vs = 0 |

### DAX Measures
```dax
Total Transaction Volume = SUM(dim_customer[total_txn_amount])

Avg Transactions per Customer = AVERAGE(dim_customer[num_transactions_last_6months])

Active Customers (Txn > 0) =
CALCULATE(COUNTROWS(dim_customer), dim_customer[num_transactions_last_6months] > 0)

Avg Ticket Size = AVERAGE(dim_customer[avg_txn_amount])
```

---

## Page 4: Churn Risk Dashboard

### Visuals
| Visual | Type | Fields |
|--------|------|--------|
| Churn Risk Distribution | 100% Stacked Bar | risk_tier, COUNT |
| Churn Probability Distribution | Histogram | churn_probability bins |
| Top 25 At-Risk Customers | Table | name, city, churn_probability, total_balance |
| Churn by Segment | Clustered Bar | segment, avg churn_probability |
| Churn by Tenure Cohort | Line | tenure_band, avg churn_probability |
| Churn vs Credit Score | Scatter | credit_score vs churn_probability |

### DAX Measures
```dax
Avg Churn Probability = AVERAGE(churn_predictions[churn_probability])

High Risk Customers =
CALCULATE(COUNTROWS(churn_predictions), churn_predictions[churn_risk_tier] = "High Risk")

Medium Risk Customers =
CALCULATE(COUNTROWS(churn_predictions), churn_predictions[churn_risk_tier] = "Medium Risk")

At-Risk AUM =
CALCULATE(
    SUM(fact_accounts[total_balance]),
    FILTER(dim_customer, dim_customer[churn_risk_tier] IN {"High Risk", "Medium Risk"})
)
```

---

## Page 5: Complaint Resolution Tracker

### Visuals
| Visual | Type | Fields |
|--------|------|--------|
| Total Complaints | Card KPI | COUNT(complaint_id) |
| Resolution Rate | Card KPI | % Resolved |
| Avg Resolution Days | Card KPI | AVG(resolution_days) |
| Complaints by Issue Type | Bar Chart | issue_type, COUNT |
| Resolution Status | Donut | Yes / No / N/A |
| Monthly Complaints Trend | Line | month, complaint_count |
| CSAT Score Gauge | Gauge | AVG(csat_score) |

### DAX Measures
```dax
Total Complaints = SUM(dim_customer[num_complaints])

Resolution Rate % =
DIVIDE(
    CALCULATE(COUNTROWS(fact_complaints), fact_complaints[resolution_status] = "Resolved"),
    COUNTROWS(fact_complaints),
    0
) * 100

Avg Resolution Days = AVERAGE(fact_complaints[resolution_days])

Unresolved Complaints =
CALCULATE(COUNTROWS(fact_complaints), fact_complaints[resolution_status] = "Pending")
```

---

## Data Model Relationships
```
dim_customer (PK: customer_id)
    ├─ fact_accounts    (FK: customer_id)  [1:1]
    ├─ fact_transactions(FK: customer_id)  [1:Many]
    ├─ fact_complaints  (FK: customer_id)  [1:Many]
    ├─ customer_segments(FK: customer_id)  [1:1]
    └─ churn_predictions(FK: customer_id)  [1:1]
```

## Import Steps (Power BI Desktop)
1. Open Power BI Desktop → **Get Data → Text/CSV**
2. Import files in this order:
   - `data/raw_customer_360.csv` → rename to `dim_customer`
   - `data/customer_segments.csv` → rename to `customer_segments`
   - `data/churn_predictions.csv` → rename to `churn_predictions`
3. **Model View** → Create relationships on `customer_id`
4. Add all DAX measures to the respective tables
5. Build each page using the visual specifications above
