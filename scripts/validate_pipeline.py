import pandas as pd

df = pd.read_csv('data/raw_customer_360.csv')

print("=" * 50)
print("   BANKING CUSTOMER 360 - PIPELINE COMPLETE")
print("=" * 50)
print(f"Total Records       : {len(df)}")
print(f"Total Columns       : {len(df.columns)}")
print(f"Unique Customers    : {df['customer_id'].nunique()}")

# Clean total_balance
df['total_balance_clean'] = pd.to_numeric(
    df['total_balance'].astype(str)
    .str.replace(r'[\$,]', '', regex=True)
    .str.replace('Rs. ', '', regex=False)
    .str.strip(),
    errors='coerce'
)

print()
print("--- Financial Overview ---")
print(f"Avg Total Balance   : Rs. {df['total_balance_clean'].mean():,.2f}")
print(f"Avg Credit Score    : {df['credit_score'].mean():.1f}")
print(f"Avg Loan Balance    : Rs. {df['loan_balance'].mean():,.2f}")
print(f"Avg CC Balance      : Rs. {df['credit_card_balance'].mean():,.2f}")

print()
print("--- Data Quality Checks ---")
print(f"NaN Credit Scores   : {df['credit_score'].isna().sum()} rows")
print(f"NaN Ages            : {df['age'].isna().sum()} rows")
print(f"NaN Genders         : {df['gender'].isna().sum()} rows")
print(f"Duplicate rows      : {df.duplicated().sum()}")

print()
print("--- Gender Distribution ---")
print(df['gender'].value_counts().to_string())

print()
print("--- Complaint Status ---")
print(df['complaint_resolved'].value_counts().to_string())

print()
print("--- Sample Customers (First 8) ---")
cols = ['customer_id', 'name', 'city', 'credit_score', 'savings_balance', 'loan_balance']
print(df[cols].head(8).to_string(index=False))

print()
print("--- dashboard/data.js ---")
with open('dashboard/data.js', 'r') as f:
    content = f.read()
print(f"File size           : {len(content):,} chars")
print(f"Donald Walker found : {'Donald Walker' in content}")
print(f"Brandon Hall found  : {'Brandon Hall' in content}")
print(f"Donald Booth found  : {'Donald Booth' in content}")
print()
print("All systems GO. Open dashboard/index.html in your browser!")
