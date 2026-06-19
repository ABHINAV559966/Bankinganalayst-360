-- ============================================================
-- BANKING CUSTOMER 360 — DATABASE SCHEMA (PostgreSQL / MySQL)
-- ============================================================

-- ── DIMENSION: CUSTOMERS ──────────────────────────────────────
CREATE TABLE dim_customer (
    customer_id     VARCHAR(10)   PRIMARY KEY,
    name            VARCHAR(100)  NOT NULL,
    age             INT,
    gender          VARCHAR(10),
    city            VARCHAR(100),
    tenure_years    DECIMAL(5,2),
    credit_score    INT,
    segment         VARCHAR(20),         -- Premium / Active / At-Risk / Dormant
    cluster_label   VARCHAR(30),         -- K-Means cluster label
    churn_risk_tier VARCHAR(20),         -- High / Medium / Low Risk
    churn_probability DECIMAL(5,4),
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── DIMENSION: PRODUCTS ───────────────────────────────────────
CREATE TABLE dim_product (
    product_id      SERIAL        PRIMARY KEY,
    product_type    VARCHAR(50)   NOT NULL,  -- Savings / Current / Loan / Credit Card
    product_code    VARCHAR(20)   UNIQUE,
    interest_rate   DECIMAL(5,2),
    min_balance     DECIMAL(15,2),
    is_active       BOOLEAN       DEFAULT TRUE
);

-- ── DIMENSION: BRANCHES / CITIES ──────────────────────────────
CREATE TABLE dim_branch (
    branch_id       SERIAL        PRIMARY KEY,
    city            VARCHAR(100)  NOT NULL,
    state           VARCHAR(100),
    branch_code     VARCHAR(20)   UNIQUE,
    region          VARCHAR(50)
);

-- ── FACT: ACCOUNTS ────────────────────────────────────────────
CREATE TABLE fact_accounts (
    account_id          SERIAL          PRIMARY KEY,
    customer_id         VARCHAR(10)     NOT NULL REFERENCES dim_customer(customer_id),
    product_id          INT             REFERENCES dim_product(product_id),
    branch_id           INT             REFERENCES dim_branch(branch_id),
    num_savings         INT             DEFAULT 0,
    num_current         INT             DEFAULT 0,
    num_loan            INT             DEFAULT 0,
    num_credit_card     INT             DEFAULT 0,
    total_balance       DECIMAL(15,2),
    savings_balance     DECIMAL(15,2),
    current_balance     DECIMAL(15,2),
    loan_balance        DECIMAL(15,2),
    credit_card_balance DECIMAL(15,2),
    product_types_count INT             DEFAULT 0,
    snapshot_date       DATE            NOT NULL,
    CONSTRAINT uq_customer_snapshot UNIQUE (customer_id, snapshot_date)
);

-- ── FACT: TRANSACTIONS ────────────────────────────────────────
CREATE TABLE fact_transactions (
    txn_id              SERIAL          PRIMARY KEY,
    customer_id         VARCHAR(10)     NOT NULL REFERENCES dim_customer(customer_id),
    account_id          INT             REFERENCES fact_accounts(account_id),
    txn_date            DATE            NOT NULL,
    txn_type            VARCHAR(30),    -- Debit / Credit / Transfer / ATM
    txn_amount          DECIMAL(15,2)   NOT NULL,
    txn_channel         VARCHAR(30),    -- Mobile / Branch / ATM / Internet
    merchant_category   VARCHAR(50),
    status              VARCHAR(20)     DEFAULT 'Completed'
);

-- ── FACT: INTERACTIONS & COMPLAINTS ───────────────────────────
CREATE TABLE fact_complaints (
    complaint_id        SERIAL          PRIMARY KEY,
    customer_id         VARCHAR(10)     NOT NULL REFERENCES dim_customer(customer_id),
    interaction_date    DATE            NOT NULL,
    issue_type          VARCHAR(100),
    channel             VARCHAR(30),    -- Branch / Phone / Email / App
    resolution_status   VARCHAR(20),    -- Resolved / Pending / Escalated
    resolved_date       DATE,
    resolution_days     INT,
    csat_score          INT             CHECK (csat_score BETWEEN 1 AND 5)
);

-- ── INDEXES ───────────────────────────────────────────────────
CREATE INDEX idx_customer_city       ON dim_customer(city);
CREATE INDEX idx_customer_segment    ON dim_customer(segment);
CREATE INDEX idx_customer_churn_risk ON dim_customer(churn_risk_tier);
CREATE INDEX idx_txn_date            ON fact_transactions(txn_date);
CREATE INDEX idx_txn_customer        ON fact_transactions(customer_id);
CREATE INDEX idx_account_customer    ON fact_accounts(customer_id);
CREATE INDEX idx_complaint_customer  ON fact_complaints(customer_id);
CREATE INDEX idx_complaint_status    ON fact_complaints(resolution_status);

-- ── VIEWS ─────────────────────────────────────────────────────
CREATE VIEW vw_customer_360 AS
SELECT
    c.customer_id,
    c.name,
    c.age,
    c.gender,
    c.city,
    c.tenure_years,
    c.credit_score,
    c.segment,
    c.cluster_label,
    c.churn_risk_tier,
    c.churn_probability,
    a.total_balance,
    a.savings_balance,
    a.loan_balance,
    a.credit_card_balance,
    a.product_types_count,
    COUNT(DISTINCT t.txn_id)       AS total_transactions,
    SUM(t.txn_amount)              AS total_txn_volume,
    COUNT(DISTINCT cp.complaint_id) AS total_complaints
FROM dim_customer c
LEFT JOIN fact_accounts a     ON c.customer_id = a.customer_id
LEFT JOIN fact_transactions t ON c.customer_id = t.customer_id
LEFT JOIN fact_complaints cp  ON c.customer_id = cp.customer_id
GROUP BY
    c.customer_id, c.name, c.age, c.gender, c.city,
    c.tenure_years, c.credit_score, c.segment, c.cluster_label,
    c.churn_risk_tier, c.churn_probability,
    a.total_balance, a.savings_balance, a.loan_balance,
    a.credit_card_balance, a.product_types_count;
