"""
Banking Customer 360 — Run Analytics Queries on SQLite Database
"""
import sqlite3
import pandas as pd

DB_PATH = 'data/banking360.db'
conn = sqlite3.connect(DB_PATH)

def run_query(title, sql):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)
    df = pd.read_sql(sql, conn)
    print(df.to_string(index=False))

# Q1: Top 10 customers by balance
run_query("TOP 10 CUSTOMERS BY BALANCE", """
    SELECT c.customer_id, c.name, c.city,
           printf('Rs. %,.0f', a.total_balance) AS total_balance,
           cs.segment, ch.churn_risk_tier
    FROM dim_customer c
    JOIN fact_accounts a        ON c.customer_id = a.customer_id
    LEFT JOIN customer_segments cs ON c.customer_id = cs.customer_id
    LEFT JOIN churn_predictions ch ON c.customer_id = ch.customer_id
    ORDER BY a.total_balance DESC LIMIT 10
""")

# Q2: Segment distribution
run_query("SEGMENT DISTRIBUTION", """
    SELECT segment,
           COUNT(*) AS customers,
           printf('Rs. %,.0f', AVG(m.total_balance)) AS avg_balance,
           ROUND(AVG(rfm_score), 1) AS avg_rfm_score
    FROM customer_segments cs
    JOIN fact_accounts m ON cs.customer_id = m.customer_id
    GROUP BY segment
    ORDER BY avg_rfm_score DESC
""")

# Q3: Churn risk summary
run_query("CHURN RISK TIER SUMMARY", """
    SELECT churn_risk_tier,
           COUNT(*) AS customers,
           ROUND(AVG(churn_probability)*100, 1) AS avg_churn_pct,
           ROUND(MIN(churn_probability)*100, 1) AS min_pct,
           ROUND(MAX(churn_probability)*100, 1) AS max_pct
    FROM churn_predictions
    GROUP BY churn_risk_tier
    ORDER BY avg_churn_pct DESC
""")

# Q4: City-wise AUM
run_query("TOP 10 CITIES BY ASSETS UNDER MANAGEMENT", """
    SELECT c.city,
           COUNT(*) AS customers,
           printf('Rs. %,.0f', SUM(a.total_balance)) AS total_aum,
           printf('Rs. %,.0f', AVG(a.total_balance)) AS avg_balance,
           ROUND(AVG(c.credit_score), 0) AS avg_credit_score
    FROM dim_customer c
    JOIN fact_accounts a ON c.customer_id = a.customer_id
    GROUP BY c.city
    ORDER BY SUM(a.total_balance) DESC LIMIT 10
""")

# Q5: Product adoption
run_query("PRODUCT ADOPTION SUMMARY", """
    SELECT
        ROUND(SUM(num_savings), 0)                          AS total_savings_accounts,
        ROUND(SUM(num_current), 0)                          AS total_current_accounts,
        ROUND(SUM(num_loan), 0)                             AS total_loans,
        ROUND(SUM(num_credit_card), 0)                      AS total_credit_cards,
        ROUND(AVG(product_types_count), 2)                  AS avg_products_per_customer,
        COUNT(CASE WHEN num_loan > 0 THEN 1 END)            AS customers_with_loan,
        COUNT(CASE WHEN num_credit_card > 0 THEN 1 END)     AS customers_with_cc
    FROM fact_accounts
""")

# Q6: High-value + high-risk customers (priority retention list)
run_query("PRIORITY RETENTION LIST (High Balance + High Churn Risk)", """
    SELECT c.customer_id, c.name, c.city,
           printf('Rs. %,.0f', a.total_balance) AS balance,
           ROUND(ch.churn_probability*100, 1) AS churn_pct,
           cs.segment
    FROM dim_customer c
    JOIN fact_accounts a        ON c.customer_id = a.customer_id
    JOIN churn_predictions ch   ON c.customer_id = ch.customer_id
    JOIN customer_segments cs   ON c.customer_id = cs.customer_id
    WHERE ch.churn_risk_tier = 'High Risk'
      AND a.total_balance > 150000
    ORDER BY a.total_balance DESC LIMIT 10
""")

# Q7: Complaint analysis
run_query("COMPLAINT RESOLUTION STATUS", """
    SELECT complaint_resolved,
           COUNT(*) AS count,
           ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM dim_customer WHERE num_complaints > 0), 1) AS pct
    FROM dim_customer
    WHERE num_complaints > 0
    GROUP BY complaint_resolved
""")

# Q8: Gender-wise analysis
run_query("GENDER-WISE FINANCIAL PROFILE", """
    SELECT
        CASE WHEN LOWER(c.gender) IN ('m','male') THEN 'Male'
             WHEN LOWER(c.gender) IN ('f','female') THEN 'Female'
             ELSE 'Other' END AS gender_group,
        COUNT(*) AS customers,
        printf('Rs. %,.0f', AVG(a.total_balance)) AS avg_balance,
        ROUND(AVG(c.credit_score), 1) AS avg_credit_score,
        ROUND(AVG(a.num_loan), 2) AS avg_loans
    FROM dim_customer c
    JOIN fact_accounts a ON c.customer_id = a.customer_id
    GROUP BY gender_group
""")

conn.close()
print("\n\nAll queries completed. Database: data/banking360.db")
