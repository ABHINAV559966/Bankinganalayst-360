"""
Banking Customer 360 — Customer Segmentation Module
RFM Scoring + K-Means Clustering
"""
import os
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import warnings
warnings.filterwarnings('ignore')

def run_segmentation():
    print("=" * 55)
    print("  CUSTOMER SEGMENTATION — RFM + K-Means Clustering")
    print("=" * 55)

    # Load enriched data
    df = pd.read_csv('data/raw_customer_360.csv')
    df = df.drop_duplicates(subset='customer_id')
    print(f"Loaded {len(df)} unique customers.")

    # ── 1. RFM SCORING ──────────────────────────────────────────
    ref_date = datetime(2026, 5, 23)

    # Recency: days since last transaction (lower = better)
    df['last_transaction_date'] = pd.to_datetime(df['last_transaction_date'], errors='coerce')
    df['recency_days'] = (ref_date - df['last_transaction_date']).dt.days.fillna(200)

    # Frequency: num_transactions_last_6months
    df['frequency'] = df['num_transactions_last_6months'].fillna(0)

    # Monetary: total_balance_clean
    df['monetary'] = pd.to_numeric(
        df['total_balance'].astype(str)
        .str.replace(r'[\$,]', '', regex=True)
        .str.replace('Rs. ', '', regex=False)
        .str.strip(), errors='coerce'
    ).fillna(0)

    # Assign RFM quintile scores (1=worst, 5=best)
    def score_col(series, ascending=True):
        labels = [1, 2, 3, 4, 5]
        if not ascending:
            labels = labels[::-1]
        try:
            return pd.qcut(series.rank(method='first'), q=5, labels=labels).astype(int)
        except Exception:
            return pd.Series([3] * len(series), index=series.index)

    df['R_score'] = score_col(df['recency_days'], ascending=False)   # lower recency = higher score
    df['F_score'] = score_col(df['frequency'], ascending=True)
    df['M_score'] = score_col(df['monetary'], ascending=True)
    df['rfm_score'] = df['R_score'] + df['F_score'] + df['M_score']

    # ── 2. SEGMENT LABELS FROM RFM ────────────────────────────
    def assign_segment(score):
        if score >= 12:
            return 'Premium'
        elif score >= 9:
            return 'Active'
        elif score >= 6:
            return 'At-Risk'
        else:
            return 'Dormant'

    df['segment'] = df['rfm_score'].apply(assign_segment)

    # ── 3. K-MEANS CLUSTERING (4 clusters) ────────────────────
    feature_cols = [
        'recency_days', 'frequency', 'monetary',
        'credit_score', 'num_complaints', 'tenure_years'
    ]
    cluster_df = df[feature_cols].copy()
    cluster_df['credit_score'] = cluster_df['credit_score'].fillna(cluster_df['credit_score'].median())
    cluster_df['tenure_years'] = cluster_df['tenure_years'].fillna(cluster_df['tenure_years'].median())

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(cluster_df)

    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    df['cluster'] = kmeans.fit_predict(X_scaled)

    # Map cluster numbers to human-readable labels by avg monetary
    cluster_means = df.groupby('cluster')['monetary'].mean().sort_values(ascending=False)
    cluster_map = {
        cluster_means.index[0]: 'High-Value',
        cluster_means.index[1]: 'Growth',
        cluster_means.index[2]: 'Standard',
        cluster_means.index[3]: 'Low-Engagement'
    }
    df['cluster_label'] = df['cluster'].map(cluster_map)

    # ── 4. SAVE OUTPUT ────────────────────────────────────────
    out_cols = [
        'customer_id', 'name', 'city', 'age', 'gender',
        'tenure_years', 'monetary', 'recency_days', 'frequency',
        'credit_score', 'num_complaints',
        'R_score', 'F_score', 'M_score', 'rfm_score',
        'segment', 'cluster', 'cluster_label'
    ]
    os.makedirs('data', exist_ok=True)
    df[out_cols].to_csv('data/customer_segments.csv', index=False)

    # ── 5. PRINT SUMMARY ──────────────────────────────────────
    print("\n--- RFM Segment Distribution ---")
    print(df['segment'].value_counts().to_string())
    print("\n--- K-Means Cluster Distribution ---")
    print(df['cluster_label'].value_counts().to_string())
    print(f"\nSaved to data/customer_segments.csv ({len(df)} rows)")

if __name__ == "__main__":
    run_segmentation()
