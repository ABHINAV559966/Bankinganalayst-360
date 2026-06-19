"""
Banking Customer 360 — Flask REST API Backend
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import numpy as np
import os

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, '..', 'data')

def load_customers():
    df = pd.read_csv(os.path.join(DATA_DIR, 'raw_customer_360.csv'))
    df = df.drop_duplicates(subset='customer_id').reset_index(drop=True)
    df['total_balance'] = pd.to_numeric(
        df['total_balance'].astype(str).str.replace(r'[\$,]', '', regex=True)
        .str.replace('Rs. ', '', regex=False).str.strip(), errors='coerce').fillna(0)
    df['credit_score'] = df['credit_score'].fillna(df['credit_score'].median())
    df['age'] = df['age'].fillna(df['age'].median())
    return df

def load_csv(name):
    path = os.path.join(DATA_DIR, name)
    return pd.read_csv(path) if os.path.exists(path) else pd.DataFrame()

df_customers = load_customers()
df_segments  = load_csv('customer_segments.csv')
df_churn     = load_csv('churn_predictions.csv')

def to_records(df):
    return df.replace({np.nan: None}).to_dict(orient='records')

@app.route('/')
def index():
    return jsonify({
        "project": "Banking Customer 360",
        "version": "1.0.0",
        "endpoints": [
            "GET /api/kpis",
            "GET /api/customers",
            "GET /api/customer/<id>",
            "GET /api/segments",
            "GET /api/churn-risk",
            "GET /api/cities",
            "GET /api/products"
        ]
    })

@app.route('/api/kpis')
def get_kpis():
    df = df_customers
    high_risk = int((df_churn['churn_risk_tier'] == 'High Risk').sum()) if not df_churn.empty else 0
    return jsonify({
        "total_customers":   int(df['customer_id'].nunique()),
        "total_aum":         round(float(df['total_balance'].sum()), 2),
        "avg_balance":       round(float(df['total_balance'].mean()), 2),
        "avg_credit_score":  round(float(df['credit_score'].mean()), 1),
        "total_complaints":  int(df['num_complaints'].sum()),
        "avg_tenure_years":  round(float(df['tenure_years'].mean()), 1),
        "total_loan_book":   round(float(df['loan_balance'].sum()), 2),
        "total_cc_exposure": round(float(df['credit_card_balance'].sum()), 2),
        "high_risk_churn":   high_risk
    })

@app.route('/api/customers')
def get_customers():
    page     = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 50))
    city     = request.args.get('city', '')
    gender   = request.args.get('gender', '')
    search   = request.args.get('search', '').lower()
    df = df_customers.copy()
    if city:
        df = df[df['city'].str.lower() == city.lower()]
    if gender:
        df = df[df['gender'].str.lower().str.contains(gender.lower(), na=False)]
    if search:
        df = df[
            df['name'].str.lower().str.contains(search, na=False) |
            df['customer_id'].str.lower().str.contains(search, na=False) |
            df['city'].str.lower().str.contains(search, na=False)
        ]
    total  = len(df)
    start  = (page - 1) * per_page
    cols   = ['customer_id','name','age','gender','city','tenure_years',
              'total_balance','credit_score','num_accounts','num_complaints','product_types_count']
    avail  = [c for c in cols if c in df.columns]
    return jsonify({
        "total": total, "page": page, "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
        "customers": to_records(df[avail].iloc[start:start + per_page])
    })

@app.route('/api/customer/<customer_id>')
def get_customer(customer_id):
    row = df_customers[df_customers['customer_id'] == customer_id]
    if row.empty:
        return jsonify({"error": f"Customer {customer_id} not found"}), 404
    record = to_records(row)[0]
    if not df_segments.empty:
        seg = df_segments[df_segments['customer_id'] == customer_id]
        if not seg.empty:
            record.update({'segment': seg.iloc[0].get('segment'),
                           'cluster_label': seg.iloc[0].get('cluster_label'),
                           'rfm_score': seg.iloc[0].get('rfm_score')})
    if not df_churn.empty:
        ch = df_churn[df_churn['customer_id'] == customer_id]
        if not ch.empty:
            record.update({'churn_probability': ch.iloc[0].get('churn_probability'),
                           'churn_risk_tier': ch.iloc[0].get('churn_risk_tier')})
    return jsonify(record)

@app.route('/api/segments')
def get_segments():
    if df_segments.empty:
        return jsonify({"error": "Run scripts/segmentation.py first"}), 404
    dist  = df_segments['segment'].value_counts().to_dict()
    clust = df_segments['cluster_label'].value_counts().to_dict()
    stats = df_segments.groupby('segment').agg(
        count=('customer_id','count'), avg_rfm=('rfm_score','mean'),
        avg_monetary=('monetary','mean')).reset_index()
    return jsonify({"segment_distribution": dist,
                    "cluster_distribution": clust,
                    "segment_stats": to_records(stats)})

@app.route('/api/churn-risk')
def get_churn_risk():
    if df_churn.empty:
        return jsonify({"error": "Run scripts/churn_prediction.py first"}), 404
    tier  = request.args.get('tier', 'High Risk')
    limit = int(request.args.get('limit', 50))
    df    = df_churn[df_churn['churn_risk_tier'] == tier].sort_values(
        'churn_probability', ascending=False).head(limit)
    return jsonify({
        "tier_filter": tier,
        "tier_distribution": df_churn['churn_risk_tier'].value_counts().to_dict(),
        "avg_churn_prob": round(float(df_churn['churn_probability'].mean()), 4),
        "customers": to_records(df)
    })

@app.route('/api/cities')
def get_cities():
    stats = df_customers.groupby('city').agg(
        customers=('customer_id','count'),
        total_balance=('total_balance','sum'),
        avg_credit_score=('credit_score','mean')).reset_index().sort_values('total_balance', ascending=False)
    return jsonify({"cities": sorted(df_customers['city'].dropna().unique().tolist()),
                    "city_stats": to_records(stats.head(20))})

@app.route('/api/products')
def get_products():
    df = df_customers
    return jsonify({
        "total_savings_accounts":      int(df['num_savings'].sum()),
        "total_current_accounts":      int(df['num_current'].sum()),
        "total_loans":                 int(df['num_loan'].sum()),
        "total_credit_cards":          int(df['num_credit_card'].sum()),
        "avg_products_per_customer":   round(float(df['product_types_count'].mean()), 2),
        "customers_with_loan":         int((df['num_loan'] > 0).sum()),
        "customers_with_cc":           int((df['num_credit_card'] > 0).sum()),
        "customers_with_savings":      int((df['num_savings'] > 0).sum()),
    })

if __name__ == '__main__':
    print("Banking Customer 360 API → http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
