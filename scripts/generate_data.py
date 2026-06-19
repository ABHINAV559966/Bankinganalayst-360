import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_banking_data():
    np.random.seed(42)
    random.seed(42)
    
    num_customers = 1500
    
    # 1. Base Customer Attributes
    customer_ids = [f"CUST{i:04d}" for i in range(1001, 1001 + num_customers)]
    
    first_names = [
        "Aarav", "Ananya", "Abhishek", "Aishwarya", "Aditya", "Amit", "Amrita", "Arjun", "Bhavna", "Chaitanya",
        "Deepak", "Divya", "Ganesh", "Gaurav", "Harini", "Ishaan", "Karthik", "Kavita", "Kunal", "Meera",
        "Nikhil", "Neha", "Pranav", "Priyanka", "Rahul", "Riya", "Rohan", "Sandeep", "Shreya", "Siddharth",
        "Suresh", "Tanvi", "Uday", "Varun", "Vikram", "Yash", "Sneha", "Rajesh", "Pooja", "Vijay",
        "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "William", "Elizabeth"
    ]
    
    last_names = [
        "Sharma", "Verma", "Gupta", "Mehra", "Joshi", "Patel", "Shah", "Rao", "Nair", "Reddy",
        "Kumar", "Singh", "Prasad", "Mishra", "Choudhury", "Bose", "Das", "Roy", "Banerjee", "Pillai",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"
    ]
    
    names = [f"{random.choice(first_names)} {random.choice(last_names)}" for _ in range(num_customers)]
    
    # Age: Normal-like distribution, standard bank customer range 18 to 85
    ages = np.random.normal(42, 14, num_customers).astype(int)
    ages = np.clip(ages, 18, 85)
    # Inject some NaN/Missing age values (about 3%)
    ages_with_nulls = [float(age) if random.random() > 0.03 else np.nan for age in ages]
    
    # Gender: Male, Female, Non-Binary with some dirty labels
    gender_options = ["Male", "Female", "Non-Binary"]
    genders = []
    for _ in range(num_customers):
        r = random.random()
        if r < 0.02:
            genders.append(np.nan)  # missing
        elif r < 0.05:
            genders.append(random.choice(["M", "F", "FEMALE", "MALE"]))  # dirty case/abbreviation
        elif r < 0.52:
            genders.append("Male")
        elif r < 0.98:
            genders.append("Female")
        else:
            genders.append("Non-Binary")
            
    # City: Top Indian cities, with inconsistent naming/spellings to clean
    cities_pool = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad", "Kolkata", "Pune", "Ahmedabad"]
    cities = []
    for _ in range(num_customers):
        r = random.random()
        if r < 0.02:
            cities.append(np.nan)  # missing
        else:
            city = random.choice(cities_pool)
            # Inject inconsistencies
            sub_r = random.random()
            if sub_r < 0.04 and city == "Bangalore":
                cities.append(random.choice(["bangalore", "Bengaluru", "bengaluru", "Blore"]))
            elif sub_r < 0.04 and city == "Mumbai":
                cities.append("mumbai")
            elif sub_r < 0.04 and city == "Delhi":
                cities.append("NEW DELHI")
            else:
                cities.append(city)
                
    # Tenure: 1 to 15 years
    tenures = np.random.randint(1, 16, num_customers)
    
    # 2. Product Holdings
    # Number of accounts of different types
    # A customer typically has 1 savings account, maybe a credit card, maybe a loan, rarely a current account (except business)
    num_savings = [np.random.choice([0, 1, 2], p=[0.05, 0.90, 0.05]) for _ in range(num_customers)]
    num_current = [np.random.choice([0, 1], p=[0.85, 0.15]) for _ in range(num_customers)]
    num_loan = [np.random.choice([0, 1, 2], p=[0.70, 0.25, 0.05]) for _ in range(num_customers)]
    num_credit_card = [np.random.choice([0, 1, 2], p=[0.40, 0.55, 0.05]) for _ in range(num_customers)]
    
    # Calculate product_types_count and total accounts
    num_accounts = []
    product_types_count = []
    for i in range(num_customers):
        cnt = num_savings[i] + num_current[i] + num_loan[i] + num_credit_card[i]
        types = 0
        if num_savings[i] > 0: types += 1
        if num_current[i] > 0: types += 1
        if num_loan[i] > 0: types += 1
        if num_credit_card[i] > 0: types += 1
        num_accounts.append(cnt)
        product_types_count.append(types)
        
    # 3. Balances (Savings, Current, Loan, Credit Card)
    # Savings: 1,000 to 500,000
    savings_bal = [np.round(np.random.exponential(45000) + 1500, 2) if ns > 0 else 0.0 for ns in num_savings]
    # Current: 5,000 to 1,000,000 (usually higher since business)
    current_bal = [np.round(np.random.exponential(120000) + 5000, 2) if nc > 0 else 0.0 for nc in num_current]
    # Loan: Outstanding balance (positive value representing debt)
    loan_bal = [np.round(np.random.exponential(250000) + 50000, 2) if nl > 0 else 0.0 for nl in num_loan]
    # Credit Card: Outstanding spent balance
    cc_bal = [np.round(np.random.exponential(15000) + 200, 2) if ncc > 0 else 0.0 for ncc in num_credit_card]
    
    # Total Balance calculation: Assets - Liabilities
    # In some tables, banks represent Total Balance as (Savings + Current). Let's do (Savings + Current - Loan - CC)
    # or let's do Savings + Current for deposit balances, and show loan/cc separately.
    # Let's define total_balance = savings_bal + current_bal
    total_balances = [np.round(s + c, 2) for s, c in zip(savings_bal, current_bal)]
    
    # Introduce "dirty" values in total_balance column in some rows (e.g. currency string format)
    total_balances_dirty = []
    for i, bal in enumerate(total_balances):
        r = random.random()
        if r < 0.02:
            total_balances_dirty.append(f"${bal:,.2f}")  # String with $ and commas
        elif r < 0.02:
            total_balances_dirty.append(f"Rs. {bal:,.2f}")  # String with Rs.
        elif r < 0.01:
            total_balances_dirty.append(np.nan)  # missing
        else:
            total_balances_dirty.append(bal)  # normal float
            
    # 4. Transactions (Last 6 Months)
    # Transactions are usually higher for active/higher balance customers
    num_txns = []
    for i in range(num_customers):
        active = (savings_bal[i] > 5000) or (current_bal[i] > 0) or (cc_bal[i] > 1000)
        if active:
            tx = int(np.random.poisson(35) + np.random.randint(0, 40))
        else:
            tx = int(np.random.poisson(5))
        num_txns.append(tx)
        
    # Transaction Amounts
    total_txn_amt = []
    for i, tx in enumerate(num_txns):
        if tx == 0:
            total_txn_amt.append(0.0)
        else:
            # total amount roughly related to transactions and balance
            base_amt = savings_bal[i] * 0.15 + current_bal[i] * 0.2 + cc_bal[i] * 0.5 + 500
            amt = np.round(np.random.exponential(base_amt) + (tx * 150), 2)
            total_txn_amt.append(amt)
            
    # Inject 0 instead of Null in num_transactions for some inactive customers (already done by poisson)
    
    # 5. Interactions & Complaints (Last 6 months)
    # Interactions: call center, emails, app logs
    num_interactions = []
    for i in range(num_customers):
        # higher complains or loan customers have more interactions
        base_int = 2 if num_loan[i] > 0 else 1
        num_int = int(np.random.poisson(base_int) + np.random.randint(0, 5))
        num_interactions.append(num_int)
        
    # Complaints: 0 to 4
    num_complaints = []
    for i in range(num_customers):
        r = random.random()
        if r < 0.85:
            num_complaints.append(0)
        elif r < 0.95:
            num_complaints.append(1)
        elif r < 0.98:
            num_complaints.append(2)
        else:
            num_complaints.append(random.choice([3, 4]))
            
    # Modify interactions count to be at least equal to complaints
    for i in range(num_customers):
        if num_interactions[i] < num_complaints[i]:
            num_interactions[i] = num_complaints[i] + random.randint(1, 3)
            
    # Complaint Resolution
    complaint_resolved = []
    for i in range(num_customers):
        if num_complaints[i] > 0:
            complaint_resolved.append(np.random.choice(["Yes", "No"], p=[0.75, 0.25]))
        else:
            complaint_resolved.append("N/A")
            
    # Interaction Issue Type
    issue_types = ["Transaction Failure", "Card Activation", "Fees & Charges", "Loan Processing", "Account Blocked", "General Inquiry"]
    interaction_issue = []
    for i in range(num_customers):
        if num_complaints[i] > 0:
            interaction_issue.append(np.random.choice(["Transaction Failure", "Fees & Charges", "Account Blocked"], p=[0.5, 0.3, 0.2]))
        elif num_interactions[i] > 0:
            interaction_issue.append(np.random.choice(issue_types + ["None"], p=[0.1, 0.1, 0.1, 0.1, 0.05, 0.25, 0.3]))
        else:
            interaction_issue.append("None")
            
    # Credit Score: 300 to 850
    # Higher credit score correlated with higher balance and lower loan defaults
    credit_scores = []
    for i in range(num_customers):
        r = random.random()
        if r < 0.06:
            credit_scores.append(np.nan)  # missing
        else:
            base = 650
            if total_balances[i] > 100000:
                base += random.randint(50, 150)
            if num_complaints[i] > 1:
                base -= random.randint(30, 100)
            score = int(np.random.normal(base, 60))
            credit_scores.append(np.clip(score, 300, 850))
            
    # Last Transaction Date: Dates within last 6 months
    # Inject inconsistent date formats!
    date_formats = ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"]
    last_txn_dates = []
    start_date = datetime(2025, 11, 23)
    for i in range(num_customers):
        if num_txns[i] == 0:
            last_txn_dates.append(np.nan)
        else:
            days_ago = random.randint(0, 180)
            txn_date = start_date + timedelta(days=days_ago)
            
            # Format injection
            r = random.random()
            if r < 0.10:
                last_txn_dates.append(txn_date.strftime("%d-%m-%Y")) # DD-MM-YYYY
            elif r < 0.10:
                last_txn_dates.append(txn_date.strftime("%d/%m/%Y")) # DD/MM/YYYY
            elif r < 0.05:
                last_txn_dates.append(txn_date.strftime("%Y/%m/%d")) # YYYY/MM/DD
            else:
                last_txn_dates.append(txn_date.strftime("%Y-%m-%d")) # Standard
                
    # Compile into DataFrame
    df = pd.DataFrame({
        "customer_id": customer_ids,
        "name": names,
        "age": ages_with_nulls,
        "gender": genders,
        "city": cities,
        "tenure_years": tenures,
        "num_accounts": num_accounts,
        "num_savings": num_savings,
        "num_current": num_current,
        "num_loan": num_loan,
        "num_credit_card": num_credit_card,
        "product_types_count": product_types_count,
        "total_balance": total_balances_dirty,
        "savings_balance": savings_bal,
        "current_balance": current_bal,
        "loan_balance": loan_bal,
        "credit_card_balance": cc_bal,
        "num_transactions_last_6months": num_txns,
        "total_txn_amount": total_txn_amt,
        "num_interactions_last_6months": num_interactions,
        "num_complaints": num_complaints,
        "complaint_resolved": complaint_resolved,
        "interaction_issue_type": interaction_issue,
        "credit_score": credit_scores,
        "last_transaction_date": last_txn_dates
    })
    
    # 6. Inject Duplicates (exact row copies and slight variations)
    # We will copy 15 rows and append them
    dup_indices = random.sample(range(num_customers), 15)
    duplicates = df.iloc[dup_indices].copy()
    # For 5 duplicates, let's keep them identical.
    # For 10 duplicates, let's change customer_id to verify ID duplicates, or keep identical. Let's keep them identical to be standard duplicates.
    df = pd.concat([df, duplicates], ignore_index=True)
    
    # Shuffle the DataFrame to mix duplicates
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Create directories
    os.makedirs("data", exist_ok=True)
    
    # Save raw CSV
    df.to_csv("data/raw_customer_360.csv", index=False)
    print("Raw noisy dataset generated at data/raw_customer_360.csv with shape:", df.shape)

if __name__ == "__main__":
    generate_banking_data()
