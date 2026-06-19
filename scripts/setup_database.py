"""
Banking Customer 360 — SQLite Database Setup & Data Loader
Creates banking360.db and loads all CSVs into proper tables
"""
import sqlite3
import pandas as pd
import numpy as np
import os

DB_PATH = 'data/banking360.db'

def clean_balance(series):
    return pd.to_numeric(
        series.astype(str)
        .str.replace(r'[\$,]', '', regex=True)
        .str.replace('Rs. ', '', regex=False)
        .str.strip(), errors='coerce'
    ).fillna(0)

def setup_database():
    print("=" * 55)
    print("  BANKING CUSTOMER 360 — SQLite Database Setup")
    print("=" * 55)

    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()

    # ── CREATE TABLES ────────────────────────────────────────────
    cur.executescript("""
    PRAGMA foreign_keys = ON;

    DROP TABLE IF EXISTS fact_complaints;
    DROP TABLE IF EXISTS fact_accounts;
    DROP TABLE IF EXISTS churn_predictions;
    DROP TABLE IF EXISTS customer_segments;
    DROP TABLE IF EXISTS dim_customer;

    CREATE TABLE dim_customer (
        customer_id          TEXT PRIMARY KEY,
        name                 TEXT,
        age                  REAL,
        gender               TEXT,
        city                 TEXT,
        tenure_years         REAL,
        credit_score         REAL,
        num_complaints       REAL,
        num_interactions     REAL,
        last_transaction_date TEXT,
        complaint_resolved   TEXT,
        interaction_issue    TEXT
    );

    CREATE TABLE fact_accounts (
        account_id           INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id          TEXT REFERENCES dim_customer(customer_id),
        num_accounts         REAL,
        num_savings          REAL,
        num_current          REAL,
        num_loan             REAL,
        num_credit_card      REAL,
        product_types_count  REAL,
        total_balance        REAL,
        avg_balance          REAL,
        savings_balance      REAL,
        current_balance      REAL,
        loan_balance         REAL,
        credit_card_balance  REAL
    );

    CREATE TABLE fact_transactions (
        txn_id               INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id          TEXT REFERENCES dim_customer(customer_id),
        num_transactions     REAL,
        total_txn_amount     REAL,
        avg_txn_amount       REAL
    );

    CREATE TABLE customer_segments (
        segment_id           INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id          TEXT REFERENCES dim_customer(customer_id),
        rfm_score            REAL,
        r_score              REAL,
        f_score              REAL,
        m_score              REAL,
        segment              TEXT,
        cluster_label        TEXT
    );

    CREATE TABLE churn_predictions (
        prediction_id        INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id          TEXT REFERENCES dim_customer(customer_id),
        churn_probability    REAL,
        churn_flag_predicted INTEGER,
        churn_risk_tier      TEXT
    );

    CREATE INDEX idx_customer_city    ON dim_customer(city);
    CREATE INDEX idx_customer_segment ON customer_segments(segment);
    CREATE INDEX idx_churn_tier       ON churn_predictions(churn_risk_tier);
    """)

    print("Tables created successfully.")

    # ── LOAD raw_customer_360.csv ────────────────────────────────
    df = pd.read_csv('data/raw_customer_360.csv')
    df = df.drop_duplicates(subset='customer_id').reset_index(drop=True)
    df['total_balance'] = clean_balance(df['total_balance'])

    # dim_customer
    cust_cols = {
        'customer_id': 'customer_id', 'name': 'name', 'age': 'age',
        'gender': 'gender', 'city': 'city', 'tenure_years': 'tenure_years',
        'credit_score': 'credit_score', 'num_complaints': 'num_complaints',
        'num_interactions_last_6months': 'num_interactions',
        'last_transaction_date': 'last_transaction_date',
        'complaint_resolved': 'complaint_resolved',
        'interaction_issue_type': 'interaction_issue'
    }
    dim_df = df[[c for c in cust_cols if c in df.columns]].copy()
    dim_df.columns = [cust_cols[c] for c in dim_df.columns]
    dim_df = dim_df.replace({np.nan: None})
    dim_df.to_sql('dim_customer', conn, if_exists='append', index=False)
    print(f"Loaded {len(dim_df)} rows into dim_customer.")

    # fact_accounts
    acc_cols = ['customer_id','num_accounts','num_savings','num_current',
                'num_loan','num_credit_card','product_types_count',
                'total_balance','avg_balance','savings_balance',
                'current_balance','loan_balance','credit_card_balance']
    acc_df = df[[c for c in acc_cols if c in df.columns]].copy()
    acc_df = acc_df.replace({np.nan: None})
    acc_df.to_sql('fact_accounts', conn, if_exists='append', index=False)
    print(f"Loaded {len(acc_df)} rows into fact_accounts.")

    # fact_transactions
    txn_cols = ['customer_id','num_transactions_last_6months',
                'total_txn_amount','avg_txn_amount']
    txn_df = df[[c for c in txn_cols if c in df.columns]].copy()
    txn_df.columns = ['customer_id','num_transactions','total_txn_amount','avg_txn_amount']
    txn_df = txn_df.replace({np.nan: None})
    txn_df.to_sql('fact_transactions', conn, if_exists='append', index=False)
    print(f"Loaded {len(txn_df)} rows into fact_transactions.")

    # ── LOAD customer_segments.csv ───────────────────────────────
    seg_path = 'data/customer_segments.csv'
    if os.path.exists(seg_path):
        seg_df = pd.read_csv(seg_path)[
            ['customer_id','rfm_score','R_score','F_score','M_score','segment','cluster_label']
        ].copy()
        seg_df.columns = ['customer_id','rfm_score','r_score','f_score','m_score','segment','cluster_label']
        seg_df = seg_df.replace({np.nan: None})
        seg_df.to_sql('customer_segments', conn, if_exists='append', index=False)
        print(f"Loaded {len(seg_df)} rows into customer_segments.")
    else:
        print("customer_segments.csv not found — skipping.")

    # ── LOAD churn_predictions.csv ───────────────────────────────
    churn_path = 'data/churn_predictions.csv'
    if os.path.exists(churn_path):
        churn_df = pd.read_csv(churn_path)[
            ['customer_id','churn_probability','churn_flag_predicted','churn_risk_tier']
        ].copy()
        churn_df = churn_df.replace({np.nan: None})
        churn_df.to_sql('churn_predictions', conn, if_exists='append', index=False)
        print(f"Loaded {len(churn_df)} rows into churn_predictions.")
    else:
        print("churn_predictions.csv not found — skipping.")

    conn.commit()

    # ── VERIFY ────────────────────────────────────────────────────
    print("\n--- Database Table Row Counts ---")
    for table in ['dim_customer','fact_accounts','fact_transactions',
                  'customer_segments','churn_predictions']:
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:<25}: {count} rows")

    # ── SAMPLE QUERY ─────────────────────────────────────────────
    print("\n--- Sample: Top 5 Customers by Balance ---")
    result = cur.execute("""
        SELECT c.customer_id, c.name, c.city,
               a.total_balance, cs.segment, ch.churn_risk_tier
        FROM dim_customer c
        JOIN fact_accounts a       ON c.customer_id = a.customer_id
        LEFT JOIN customer_segments cs ON c.customer_id = cs.customer_id
        LEFT JOIN churn_predictions ch ON c.customer_id = ch.customer_id
        ORDER BY a.total_balance DESC LIMIT 5
    """).fetchall()
    for row in result:
        print(f"  {row[0]} | {row[1]:<22} | {row[2]:<18} | Rs.{row[3]:>12,.0f} | {row[4]} | {row[5]}")

    conn.close()
    print(f"\nDatabase saved at: {os.path.abspath(DB_PATH)}")

if __name__ == "__main__":
    setup_database()
