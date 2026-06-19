-- ============================================================
-- BANKING CUSTOMER 360 — ANALYTICS QUERIES
-- ============================================================

-- ── Q1: TOP 20 CUSTOMERS BY TOTAL BALANCE ─────────────────────
SELECT
    c.customer_id,
    c.name,
    c.city,
    c.segment,
    a.total_balance,
    a.loan_balance,
    c.credit_score
FROM dim_customer c
JOIN fact_accounts a ON c.customer_id = a.customer_id
ORDER BY a.total_balance DESC
LIMIT 20;


-- ── Q2: CHURN RISK COHORT — HIGH RISK CUSTOMERS ───────────────
SELECT
    customer_id, name, city, tenure_years,
    credit_score, churn_probability, churn_risk_tier, segment
FROM dim_customer
WHERE churn_risk_tier = 'High Risk'
ORDER BY churn_probability DESC;


-- ── Q3: CITY-WISE ASSETS UNDER MANAGEMENT (AUM) ───────────────
SELECT
    c.city,
    COUNT(DISTINCT c.customer_id)     AS customer_count,
    SUM(a.total_balance)              AS total_aum,
    AVG(a.total_balance)              AS avg_balance,
    AVG(c.credit_score)               AS avg_credit_score
FROM dim_customer c
JOIN fact_accounts a ON c.customer_id = a.customer_id
GROUP BY c.city
ORDER BY total_aum DESC
LIMIT 20;


-- ── Q4: SEGMENT-WISE PERFORMANCE SUMMARY ─────────────────────
SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id)        AS customer_count,
    ROUND(AVG(a.total_balance), 2)       AS avg_balance,
    ROUND(AVG(c.credit_score), 1)        AS avg_credit_score,
    ROUND(AVG(c.churn_probability), 4)   AS avg_churn_prob,
    SUM(a.loan_balance)                  AS total_loan_exposure,
    SUM(a.credit_card_balance)           AS total_cc_exposure
FROM dim_customer c
JOIN fact_accounts a ON c.customer_id = a.customer_id
GROUP BY c.segment
ORDER BY avg_balance DESC;


-- ── Q5: MONTHLY TRANSACTION TRENDS ────────────────────────────
SELECT
    DATE_TRUNC('month', txn_date)   AS txn_month,
    COUNT(txn_id)                   AS transaction_count,
    SUM(txn_amount)                 AS total_volume,
    AVG(txn_amount)                 AS avg_ticket_size,
    COUNT(DISTINCT customer_id)     AS active_customers
FROM fact_transactions
GROUP BY txn_month
ORDER BY txn_month;


-- ── Q6: COMPLAINT RESOLUTION RATE BY ISSUE TYPE ───────────────
SELECT
    issue_type,
    COUNT(complaint_id)                              AS total_complaints,
    SUM(CASE WHEN resolution_status = 'Resolved'
             THEN 1 ELSE 0 END)                      AS resolved_count,
    ROUND(
        100.0 * SUM(CASE WHEN resolution_status = 'Resolved'
                         THEN 1 ELSE 0 END)
        / COUNT(complaint_id), 2
    )                                                AS resolution_rate_pct,
    ROUND(AVG(resolution_days), 1)                   AS avg_resolution_days
FROM fact_complaints
GROUP BY issue_type
ORDER BY total_complaints DESC;


-- ── Q7: PRODUCT CROSS-SELL OPPORTUNITY ───────────────────────
-- Customers with only 1 product who have high credit scores
SELECT
    c.customer_id, c.name, c.city, c.credit_score, c.tenure_years,
    a.product_types_count,
    a.total_balance,
    c.segment
FROM dim_customer c
JOIN fact_accounts a ON c.customer_id = a.customer_id
WHERE a.product_types_count = 1
  AND c.credit_score > 700
  AND c.segment IN ('Premium', 'Active')
ORDER BY a.total_balance DESC;


-- ── Q8: DORMANT CUSTOMERS (NO TRANSACTIONS IN 6 MONTHS) ───────
SELECT
    c.customer_id, c.name, c.city,
    c.tenure_years, c.segment, c.churn_risk_tier,
    a.total_balance
FROM dim_customer c
JOIN fact_accounts a ON c.customer_id = a.customer_id
WHERE c.customer_id NOT IN (
    SELECT DISTINCT customer_id
    FROM fact_transactions
    WHERE txn_date >= CURRENT_DATE - INTERVAL '6 months'
)
ORDER BY a.total_balance DESC;


-- ── Q9: HIGH-VALUE LOAN CUSTOMERS AT RISK ─────────────────────
SELECT
    c.customer_id, c.name, c.city, c.credit_score,
    a.loan_balance, c.churn_probability, c.churn_risk_tier,
    cp.total_complaints
FROM dim_customer c
JOIN fact_accounts a ON c.customer_id = a.customer_id
LEFT JOIN (
    SELECT customer_id, COUNT(*) AS total_complaints
    FROM fact_complaints GROUP BY customer_id
) cp ON c.customer_id = cp.customer_id
WHERE a.loan_balance > 100000
  AND c.churn_risk_tier IN ('High Risk', 'Medium Risk')
ORDER BY a.loan_balance DESC;


-- ── Q10: GENDER-WISE PRODUCT ADOPTION ─────────────────────────
SELECT
    c.gender,
    COUNT(DISTINCT c.customer_id)          AS customers,
    ROUND(AVG(a.num_savings), 2)           AS avg_savings_accounts,
    ROUND(AVG(a.num_current), 2)           AS avg_current_accounts,
    ROUND(AVG(a.num_loan), 2)              AS avg_loans,
    ROUND(AVG(a.num_credit_card), 2)       AS avg_credit_cards,
    ROUND(AVG(a.product_types_count), 2)   AS avg_products
FROM dim_customer c
JOIN fact_accounts a ON c.customer_id = a.customer_id
WHERE c.gender IN ('Male', 'Female')
GROUP BY c.gender;


-- ── Q11: CREDIT SCORE BAND ANALYSIS ───────────────────────────
SELECT
    CASE
        WHEN credit_score >= 750 THEN 'Excellent (750-850)'
        WHEN credit_score >= 700 THEN 'Good (700-749)'
        WHEN credit_score >= 650 THEN 'Fair (650-699)'
        WHEN credit_score >= 580 THEN 'Poor (580-649)'
        ELSE 'Very Poor (<580)'
    END AS credit_band,
    COUNT(customer_id)                     AS customer_count,
    ROUND(AVG(churn_probability), 4)       AS avg_churn_prob
FROM dim_customer
WHERE credit_score IS NOT NULL
GROUP BY credit_band
ORDER BY MIN(credit_score) DESC;


-- ── Q12: TOP CITIES BY COMPLAINT VOLUME ───────────────────────
SELECT
    c.city,
    COUNT(cp.complaint_id)                 AS total_complaints,
    COUNT(DISTINCT c.customer_id)          AS affected_customers,
    ROUND(AVG(cp.resolution_days), 1)      AS avg_resolution_days
FROM dim_customer c
JOIN fact_complaints cp ON c.customer_id = cp.customer_id
GROUP BY c.city
ORDER BY total_complaints DESC
LIMIT 15;


-- ── Q13: TENURE COHORT — BALANCE AND CHURN ────────────────────
SELECT
    CASE
        WHEN tenure_years < 2  THEN '0-2 Years'
        WHEN tenure_years < 5  THEN '2-5 Years'
        WHEN tenure_years < 10 THEN '5-10 Years'
        ELSE '10+ Years'
    END AS tenure_band,
    COUNT(customer_id)                     AS customers,
    ROUND(AVG(churn_probability), 4)       AS avg_churn_prob
FROM dim_customer
GROUP BY tenure_band
ORDER BY MIN(tenure_years);


-- ── Q14: DAILY TRANSACTION VOLUME (LAST 30 DAYS) ──────────────
SELECT
    txn_date,
    COUNT(txn_id)       AS txn_count,
    SUM(txn_amount)     AS daily_volume,
    AVG(txn_amount)     AS avg_amount
FROM fact_transactions
WHERE txn_date >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY txn_date
ORDER BY txn_date;


-- ── Q15: UPSELL CANDIDATES — HIGH BALANCE, NO CREDIT CARD ─────
SELECT
    c.customer_id, c.name, c.city, c.credit_score,
    a.total_balance, a.savings_balance, c.segment
FROM dim_customer c
JOIN fact_accounts a ON c.customer_id = a.customer_id
WHERE a.num_credit_card = 0
  AND a.total_balance > 75000
  AND c.credit_score >= 680
  AND c.churn_risk_tier = 'Low Risk'
ORDER BY a.total_balance DESC;
