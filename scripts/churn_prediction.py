"""
Banking Customer 360 — Churn Prediction Module
Random Forest Classifier with feature engineering
"""
import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, classification_report, confusion_matrix
)
import warnings
warnings.filterwarnings('ignore')

def run_churn_prediction():
    print("=" * 55)
    print("  CHURN PREDICTION — Random Forest Classifier")
    print("=" * 55)

    # ── 1. LOAD DATA ────────────────────────────────────────────
    df = pd.read_csv('data/raw_customer_360.csv')
    df = df.drop_duplicates(subset='customer_id').reset_index(drop=True)
    print(f"Loaded {len(df)} unique customers.")

    # Clean total_balance
    df['total_balance_clean'] = pd.to_numeric(
        df['total_balance'].astype(str)
        .str.replace(r'[\$,]', '', regex=True)
        .str.replace('Rs. ', '', regex=False).str.strip(),
        errors='coerce'
    ).fillna(0)

    # ── 2. DEFINE CHURN LABEL ───────────────────────────────────
    # Churn = customer who has low activity, high complaints, low balance
    ref_date = pd.Timestamp('2026-05-23')
    df['last_transaction_date'] = pd.to_datetime(df['last_transaction_date'], errors='coerce')
    df['recency_days'] = (ref_date - df['last_transaction_date']).dt.days.fillna(200)

    # Rule-based churn label (realistic proxy)
    df['churn_flag'] = (
        (df['recency_days'] > 120) |
        (df['num_transactions_last_6months'] == 0) |
        (
            (df['num_complaints'] >= 2) &
            (df['num_interactions_last_6months'] <= 1)
        )
    ).astype(int)

    # Add noise to avoid perfect separability (5% flip)
    np.random.seed(42)
    flip_idx = np.random.choice(len(df), size=int(0.05 * len(df)), replace=False)
    df.loc[flip_idx, 'churn_flag'] = 1 - df.loc[flip_idx, 'churn_flag']

    # ── 3. FEATURE ENGINEERING ──────────────────────────────────
    df['credit_score'] = df['credit_score'].fillna(df['credit_score'].median())
    df['age'] = df['age'].fillna(df['age'].median())
    df['tenure_years'] = df['tenure_years'].fillna(df['tenure_years'].median())

    # Encode gender
    le = LabelEncoder()
    df['gender_enc'] = le.fit_transform(
        df['gender'].fillna('Unknown').astype(str).str.lower()
        .str.replace('male', 'm', regex=False)
        .str.replace('female', 'f', regex=False)
        .str.replace('m', 'Male', regex=False)
        .str.replace('f', 'Female', regex=False)
    )

    features = [
        'age', 'tenure_years', 'num_accounts', 'total_balance_clean',
        'num_transactions_last_6months', 'total_txn_amount', 'avg_txn_amount',
        'num_interactions_last_6months', 'num_complaints', 'credit_score',
        'recency_days', 'savings_balance', 'current_balance',
        'loan_balance', 'credit_card_balance', 'product_types_count',
        'num_savings', 'num_current', 'num_loan', 'num_credit_card',
        'gender_enc'
    ]

    X = df[features].fillna(0)
    y = df['churn_flag']

    print(f"\nChurn Distribution:\n{y.value_counts().to_string()}")
    print(f"Churn Rate: {y.mean():.1%}")

    # ── 4. TRAIN / TEST SPLIT ───────────────────────────────────
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc = scaler.transform(X_test)

    # ── 5. RANDOM FOREST MODEL ──────────────────────────────────
    rf = RandomForestClassifier(
        n_estimators=200, max_depth=8, min_samples_split=5,
        class_weight='balanced', random_state=42, n_jobs=-1
    )
    rf.fit(X_train_sc, y_train)

    y_pred = rf.predict(X_test_sc)
    y_prob = rf.predict_proba(X_test_sc)[:, 1]

    acc   = accuracy_score(y_test, y_pred)
    prec  = precision_score(y_test, y_pred, zero_division=0)
    rec   = recall_score(y_test, y_pred, zero_division=0)
    f1    = f1_score(y_test, y_pred, zero_division=0)
    auc   = roc_auc_score(y_test, y_prob)
    cv_f1 = cross_val_score(rf, X_train_sc, y_train, cv=5, scoring='f1').mean()

    print(f"\n--- Model Performance ---")
    print(f"Accuracy  : {acc:.4f}")
    print(f"Precision : {prec:.4f}")
    print(f"Recall    : {rec:.4f}")
    print(f"F1 Score  : {f1:.4f}")
    print(f"ROC-AUC   : {auc:.4f}")
    print(f"CV F1     : {cv_f1:.4f}")

    # ── 6. FEATURE IMPORTANCE ───────────────────────────────────
    fi = pd.Series(rf.feature_importances_, index=features).sort_values(ascending=False)
    print(f"\n--- Top 10 Churn Predictors ---")
    print(fi.head(10).to_string())

    # ── 7. PREDICT ON ALL CUSTOMERS ────────────────────────────
    X_all = df[features].fillna(0)
    X_all_sc = scaler.transform(X_all)
    df['churn_probability'] = rf.predict_proba(X_all_sc)[:, 1]
    df['churn_flag_predicted'] = rf.predict(X_all_sc)

    # Churn risk tier
    def risk_tier(prob):
        if prob >= 0.70:
            return 'High Risk'
        elif prob >= 0.40:
            return 'Medium Risk'
        else:
            return 'Low Risk'
    df['churn_risk_tier'] = df['churn_probability'].apply(risk_tier)

    # ── 8. SAVE OUTPUTS ─────────────────────────────────────────
    out_cols = [
        'customer_id', 'name', 'city', 'age', 'tenure_years',
        'total_balance_clean', 'credit_score', 'num_complaints',
        'recency_days', 'num_transactions_last_6months',
        'churn_probability', 'churn_flag_predicted', 'churn_risk_tier'
    ]
    os.makedirs('data', exist_ok=True)
    df[out_cols].to_csv('data/churn_predictions.csv', index=False)

    # Save metrics report
    os.makedirs('reports', exist_ok=True)
    with open('reports/churn_model_metrics.txt', 'w') as f:
        f.write("BANKING CUSTOMER 360 — CHURN PREDICTION MODEL METRICS\n")
        f.write("=" * 55 + "\n")
        f.write(f"Model          : Random Forest Classifier\n")
        f.write(f"Train Size     : {len(X_train)}\n")
        f.write(f"Test Size      : {len(X_test)}\n")
        f.write(f"Features Used  : {len(features)}\n\n")
        f.write(f"Accuracy       : {acc:.4f}\n")
        f.write(f"Precision      : {prec:.4f}\n")
        f.write(f"Recall         : {rec:.4f}\n")
        f.write(f"F1 Score       : {f1:.4f}\n")
        f.write(f"ROC-AUC        : {auc:.4f}\n")
        f.write(f"CV F1 (5-fold) : {cv_f1:.4f}\n\n")
        f.write("Confusion Matrix:\n")
        f.write(str(confusion_matrix(y_test, y_pred)) + "\n\n")
        f.write("Classification Report:\n")
        f.write(classification_report(y_test, y_pred))
        f.write("\nTop Feature Importances:\n")
        f.write(fi.head(10).to_string())

    # Risk distribution
    print(f"\n--- Churn Risk Tier Distribution ---")
    print(df['churn_risk_tier'].value_counts().to_string())
    print(f"\nSaved to data/churn_predictions.csv ({len(df)} rows)")
    print(f"Saved metrics to reports/churn_model_metrics.txt")

if __name__ == "__main__":
    run_churn_prediction()
