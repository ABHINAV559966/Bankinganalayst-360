import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def enrich_user_dataset():
    np.random.seed(42)
    random.seed(42)
    
    raw_user_path = 'data/user_provided_raw.csv'
    if not os.path.exists(raw_user_path):
        print("Error: user_provided_raw.csv not found!")
        return
        
    df = pd.read_csv(raw_user_path)
    print(f"Loaded user dataset with {len(df)} rows.")
    
    # 1. Format customer ID to CUSTXXXX
    df['customer_id'] = df['customer_id'].apply(lambda x: f"CUST{int(x):04d}")
    
    # 2. Map 'tenure' to 'tenure_years'
    df['tenure_years'] = df['tenure'].astype(float)
    df.drop(columns=['tenure'], inplace=True, errors='ignore')
    
    # 3. Inject dirty/null values in Age column (approx. 3%)
    df['age'] = df['age'].astype(float)
    age_null_indices = df.sample(frac=0.03, random_state=42).index
    df.loc[age_null_indices, 'age'] = np.nan
    
    # 4. Standardize/dirty gender names slightly (e.g. M, F, Male, Female, FEMALE, MALE)
    genders = []
    for idx, row in df.iterrows():
        g = str(row['gender']).strip()
        r = random.random()
        if r < 0.03:
            genders.append(np.nan)
        elif r < 0.08:
            if g.upper() in ['M', 'MALE']:
                genders.append(random.choice(['M', 'MALE', 'male']))
            else:
                genders.append(random.choice(['F', 'FEMALE', 'female']))
        else:
            genders.append('Male' if g.upper() in ['M', 'MALE'] else 'Female')
    df['gender'] = genders
    
    # 5. Split total_balance into savings_balance and current_balance based on product accounts held
    savings_bal = []
    current_bal = []
    for idx, row in df.iterrows():
        total_bal = float(row['total_balance'])
        ns = float(row['num_savings'])
        nc = float(row['num_current'])
        
        if ns > 0 and nc > 0:
            # Split: 75% savings, 25% current
            savings_bal.append(round(total_bal * 0.75, 2))
            current_bal.append(round(total_bal * 0.25, 2))
        elif ns > 0:
            savings_bal.append(round(total_bal, 2))
            current_bal.append(0.0)
        elif nc > 0:
            savings_bal.append(0.0)
            current_bal.append(round(total_bal, 2))
        else:
            # If both are 0 but total_balance > 0, assume it's savings
            savings_bal.append(round(total_bal, 2))
            current_bal.append(0.0)
            
    df['savings_balance'] = savings_bal
    df['current_balance'] = current_bal
    
    # Dirty some total_balance rows (currency string formatting, approx 2%)
    total_balances_dirty = []
    for idx, row in df.iterrows():
        bal = float(row['total_balance'])
        r = random.random()
        if r < 0.015:
            total_balances_dirty.append(f"${bal:,.2f}")
        elif r < 0.015:
            total_balances_dirty.append(f"Rs. {bal:,.2f}")
        else:
            total_balances_dirty.append(bal)
    df['total_balance'] = total_balances_dirty
    
    # 6. Generate loan_balance and credit_card_balance
    loan_bal = []
    cc_bal = []
    for idx, row in df.iterrows():
        nl = float(row['num_loan'])
        ncc = float(row['num_credit_card'])
        
        if nl > 0:
            loan_bal.append(round(np.random.exponential(120000) + 15000, 2))
        else:
            loan_bal.append(0.0)
            
        if ncc > 0:
            cc_bal.append(round(np.random.exponential(12000) + 500, 2))
        else:
            cc_bal.append(0.0)
            
    df['loan_balance'] = loan_bal
    df['credit_card_balance'] = cc_bal
    
    # 7. Generate resolved complaints status and interaction types
    complaint_resolved = []
    interaction_issue = []
    issue_types = ["Transaction Failure", "Card Activation", "Fees & Charges", "Loan Processing", "Account Blocked", "General Inquiry"]
    
    for idx, row in df.iterrows():
        nc = float(row['num_complaints'])
        ni = float(row['num_interactions_last_6months'])
        
        if nc > 0:
            complaint_resolved.append(random.choice(["Yes", "No", "Yes", "Yes"])) # ~75% yes
            interaction_issue.append(random.choice(["Transaction Failure", "Fees & Charges", "Account Blocked"]))
        else:
            complaint_resolved.append("N/A")
            if ni > 0:
                interaction_issue.append(random.choice(issue_types + ["None"]))
            else:
                interaction_issue.append("None")
                
    df['complaint_resolved'] = complaint_resolved
    df['interaction_issue_type'] = interaction_issue
    
    # 8. Generate credit_score with some NaN entries (approx. 5%)
    credit_scores = []
    for idx, row in df.iterrows():
        r = random.random()
        if r < 0.05:
            credit_scores.append(np.nan)
        else:
            base = 650
            total_bal = float(str(row['total_balance']).replace('$', '').replace('Rs.', '').replace(',', '').strip() or 0)
            if total_bal > 100000:
                base += random.randint(50, 150)
            if float(row['num_complaints']) > 1:
                base -= random.randint(35, 95)
            score = int(np.random.normal(base, 65))
            credit_scores.append(np.clip(score, 300, 850))
    df['credit_score'] = credit_scores
    
    # 9. Generate mixed-format last_transaction_date for active customers
    last_txn_dates = []
    start_date = datetime(2025, 11, 23)
    for idx, row in df.iterrows():
        tx = float(row['num_transactions_last_6months'])
        if tx == 0:
            last_txn_dates.append(np.nan)
        else:
            days_ago = random.randint(0, 180)
            txn_date = start_date + timedelta(days=days_ago)
            r = random.random()
            if r < 0.08:
                last_txn_dates.append(txn_date.strftime("%d-%m-%Y"))
            elif r < 0.08:
                last_txn_dates.append(txn_date.strftime("%d/%m/%Y"))
            elif r < 0.04:
                last_txn_dates.append(txn_date.strftime("%Y/%m/%d"))
            else:
                last_txn_dates.append(txn_date.strftime("%Y-%m-%d"))
    df['last_transaction_date'] = last_txn_dates
    
    # 10. Shuffle and replicate exactly 15 duplicates to ensure duplicate checking in notebook runs perfectly
    dup_indices = random.sample(range(len(df)), 15)
    duplicates = df.iloc[dup_indices].copy()
    df = pd.concat([df, duplicates], ignore_index=True)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save enriched raw dataset
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/raw_customer_360.csv', index=False)
    print(f"Successfully processed user dataset and saved enriched version at data/raw_customer_360.csv with shape {df.shape}.")

if __name__ == "__main__":
    enrich_user_dataset()
