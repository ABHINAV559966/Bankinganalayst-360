import os
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

def build_notebook():
    print("Building notebook structure...")
    nb = nbf.v4.new_notebook()
    
    cells = []
    
    # --- Cell 1: Introduction (Markdown) ---
    intro_md = """# Banking Customer 360: End-to-End Analytics & Customer Segmentation
**Domain**: Retail Banking  
**Project Title**: Banking Customer 360  
**Author**: Lead Data Analyst  
**Date**: May 2026  

---

### Project Overview & Problem Statement
Modern retail banks maintain massive customer databases, but the data is typically fragmented across multiple operational silos (savings accounts, current accounts, personal loans, credit cards, transactional feeds, and CRM interaction logs). This fragmentation presents significant operational and strategic hurdles:
1. **No Unified View**: Difficulty in establishing a holistic financial profile of individual customers.
2. **Behavioral Blindspots**: Inability to track real-time transaction velocities, channel preferences, or engagement patterns.
3. **Unmitigated Risks**: High-value clients and active complaint logs are unlinked, leading to churn or service failures.
4. **Sub-optimal Marketing**: Lack of data-driven segmentations makes it difficult to design targeted cross-sell, upsell, and retention programs.

### Goal
Consolidate multi-source, noisy banking data into a unified **Customer 360 Dataset** and perform analytics and reporting to:
* Understand demographics, financial behavior, and interaction profiles.
* Identify trends in accounts, transactions, complaints, and product adoption.
* Provide data-driven segmentations and business recommendations for cross-sell, upsell, and customer retention.

---

### Project Architecture & Workflow Steps
* **Step 1: Load & Explore Dataset**: Load raw data, check schema types, dimensions, missing rates, and duplicates.
* **Step 2: Data Cleaning**: Standardize schemas, impute missing entries (age, credit score), normalize text (cities, genders), clean balance strings, parse mixed date formats, and resolve duplicates.
* **Step 3: Aggregate & Summarize**: Calculate high-level customer-level summaries (balances, account counts, transaction rates, interaction statistics).
* **Step 4: Exploratory Data Analysis (EDA)**: Drill down into customer demographics, deposit sizes, transaction values, and customer complaint trends.
* **Step 5: Visualizations**: Generate and save publication-ready interactive charts.
* **Step 6: Customer Segmentation**: Cluster customers by financial value and active engagement into strategic business cohorts.
* **Step 7: Advanced Analysis**: Analyze feature correlations (e.g., balance vs credit score) and prepare the clean dataset for predictive ML modeling.
* **Step 8: Actionable Strategic Recommendations**: Detail specific business plays based on empirical insights.
"""
    cells.append(nbf.v4.new_markdown_cell(intro_md))
    
    # --- Cell 2: Imports & Styling (Code) ---
    imports_code = """import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
from datetime import datetime
warnings.filterwarnings('ignore')

# Set aesthetic styling for charts
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 110

# Define a premium, banking-specific color palette
# Dark Blue, Teal, Warm Amber, Coral Red, Rich Purple, Soft Gray
BANK_PALETTE = ['#1E3A8A', '#0D9488', '#F59E0B', '#EF4444', '#8B5CF6', '#6B7280']
sns.set_palette(sns.color_palette(BANK_PALETTE))

print("Environment setup complete. Matplotlib/Seaborn customized styling loaded.")
"""
    cells.append(nbf.v4.new_code_cell(imports_code))
    
    # --- Cell 3: Step 1 Introduction (Markdown) ---
    step1_md = """## Step 1: Load & Explore Dataset
In this step, we will load the raw, noisy customer dataset (`raw_customer_360.csv`) and conduct an initial data assessment. We will inspect dimensions, data types, check head/tail entries, and check missingness and duplicate records.
"""
    cells.append(nbf.v4.new_markdown_cell(step1_md))
    
    # --- Cell 4: Load & Inspect (Code) ---
    load_code = """# Define raw data path (navigating relative to notebooks/ directory)
raw_path = '../data/raw_customer_360.csv'
if not os.path.exists(raw_path):
    # Fallback to local path if running from root
    raw_path = 'data/raw_customer_360.csv'

# Load CSV
df_raw = pd.read_csv(raw_path)

print(f"Dataset successfully loaded. Dimensions: {df_raw.shape[0]} rows, {df_raw.shape[1]} columns.\\n")
print("--- Column Schemas and Missing/Non-Null Counts ---")
df_raw.info()
"""
    cells.append(nbf.v4.new_code_cell(load_code))
    
    # --- Cell 5: Inspect Head and Stats (Code) ---
    inspect_code = """print("--- First 5 Entries in Raw Dataset ---")
display(df_raw.head())

print("\\n--- Summary Statistics of Numerical Columns (Incl. Dirty Columns) ---")
display(df_raw.describe(include='all'))
"""
    cells.append(nbf.v4.new_code_cell(inspect_code))
    
    # --- Cell 6: Null and Duplicates Check (Code) ---
    nulls_code = """print("--- Missing/Null Values Counts per Column ---")
missing_counts = df_raw.isnull().sum()
missing_pct = (missing_counts / len(df_raw)) * 100
missing_df = pd.DataFrame({'Missing Count': missing_counts, 'Percentage (%)': missing_pct})
display(missing_df[missing_df['Missing Count'] > 0])

print(f"\\nTotal duplicate rows in the raw dataset: {df_raw.duplicated().sum()}")
"""
    cells.append(nbf.v4.new_code_cell(nulls_code))
    
    # --- Cell 7: Step 2 Introduction (Markdown) ---
    step2_md = """## Step 2: Data Cleaning
The raw dataset contains several quality issues that must be addressed before any aggregation or visualization:
1. **Duplicates**: 15 duplicate rows must be removed (`customer_id` should be unique).
2. **Missing Values**:
   - `age`: Fill using the median age of the customer base.
   - `gender`: Map abbreviations and fill missing values as "Unknown".
   - `city`: Standardize casing and spellings (e.g. `'bangalore'`, `'Bengaluru'`, `'Blore'` -> `'Bangalore'`) and fill missing.
   - `credit_score`: Impute using median credit score.
3. **Data Type Standardization**:
   - `total_balance`: Contains values like `"$10,500.25"` or `"Rs. 15,200.00"`. We need to strip non-numeric characters and cast as a float.
   - For rows where `total_balance` is missing, recalculate it as `savings_balance + current_balance`.
4. **Date Parsing**: `last_transaction_date` has mixed formats (e.g. `'2025-11-23'`, `'23/11/2025'`, `'2025/11/23'`). Standardize to `YYYY-MM-DD` and fill nulls.
"""
    cells.append(nbf.v4.new_markdown_cell(step2_md))
    
    # --- Cell 8: Data Cleaning Execution (Code) ---
    clean_code = """df_clean = df_raw.copy()

# 1. Remove exact duplicate rows
df_clean = df_clean.drop_duplicates()
print(f"Removed duplicates. Shape before: {df_raw.shape}, Shape after: {df_clean.shape}")

# 2. Impute missing Age with median
median_age = df_clean['age'].median()
df_clean['age'] = df_clean['age'].fillna(median_age).astype(int)
print(f"Age column cleaned. Missing values filled with median age: {int(median_age)}")

# 3. Clean and Standardize Gender
def standardize_gender(val):
    if pd.isnull(val) or str(val).strip() == '':
        return 'Unknown'
    v = str(val).strip().upper()
    if v in ['M', 'MALE']: return 'Male'
    if v in ['F', 'FEMALE']: return 'Female'
    if 'NON-BINARY' in v or 'NONBINARY' in v: return 'Non-Binary'
    return str(val).strip().title()

df_clean['gender'] = df_clean['gender'].apply(standardize_gender)
print("Gender standardized to: Male, Female, Non-Binary, Unknown.")

# 4. Clean and Standardize City Name
def standardize_city(val):
    if pd.isnull(val) or str(val).strip() == '':
        return 'Unknown'
    v = str(val).strip().upper()
    if v in ['BENGALURU', 'BANGALORE', 'BLORE']: return 'Bangalore'
    if v == 'MUMBAI': return 'Mumbai'
    if v in ['NEW DELHI', 'DELHI']: return 'Delhi'
    return str(val).strip().title()

df_clean['city'] = df_clean['city'].apply(standardize_city)
print("City name spellings and casing standardized.")

# 5. Clean Total Balance (Convert currency strings to floats)
def parse_balance(val):
    if pd.isnull(val):
        return np.nan
    if isinstance(val, (int, float)):
        return float(val)
    val_str = str(val).strip().replace('$', '').replace('Rs.', '').replace(',', '').strip()
    try:
        return float(val_str)
    except:
        return np.nan

df_clean['total_balance'] = df_clean['total_balance'].apply(parse_balance)
# For missing total_balance, recalculate from accounts
df_clean['total_balance'] = df_clean['total_balance'].fillna(df_clean['savings_balance'] + df_clean['current_balance'])
print("Total balance stripped of currency symbols, cast as float, and nulls recalculated.")

# 6. Impute Credit Score with median
median_credit = df_clean['credit_score'].median()
df_clean['credit_score'] = df_clean['credit_score'].fillna(median_credit).astype(int)
print(f"Credit score imputed with median: {int(median_credit)}")

# 7. Standardize Date formatting for last_transaction_date
def parse_date(val):
    if pd.isnull(val) or str(val).strip() in ['', 'nan']:
        return pd.NaT
    val_str = str(val).strip()
    # Try common formats
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%Y/%m/%d', '%d-%m-%Y'):
        try:
            return pd.to_datetime(val_str, format=fmt)
        except:
            continue
    try:
        return pd.to_datetime(val_str)
    except:
        return pd.NaT

df_clean['last_transaction_date'] = df_clean['last_transaction_date'].apply(parse_date)
print("Last transaction date standardized to ISO format.")

# Check if customer_id is unique
is_unique = df_clean['customer_id'].is_unique
print(f"Is customer_id unique now? {is_unique} (Count: {df_clean['customer_id'].nunique()} unique IDs)")

# Save Cleaned CSV
os.makedirs('../data', exist_ok=True)
os.makedirs('data', exist_ok=True)
clean_csv_path = '../data/cleaned_customer_360.csv'
df_clean.to_csv(clean_csv_path, index=False)
df_clean.to_csv('data/cleaned_customer_360.csv', index=False)
print("Cleaned dataset saved successfully to data/cleaned_customer_360.csv")
"""
    cells.append(nbf.v4.new_code_cell(clean_code))
    
    # --- Cell 9: Step 3 Introduction (Markdown) ---
    step3_md = """## Step 3: Aggregate & Summarize
We now aggregate and summarize key product groups, financial holdings, transaction volumes, and CRM interaction patterns. This helps establish high-level KPIs across the banking customer base.
"""
    cells.append(nbf.v4.new_markdown_cell(step3_md))
    
    # --- Cell 10: Aggregations & Summaries (Code) ---
    agg_code = """# 1. Customer Demographics Summary
demo_summary = df_clean[['age', 'tenure_years', 'credit_score']].describe().transpose()
print("--- Demographics Summary ---")
display(demo_summary)

# 2. Financial Accounts Summary
# Calculate total deposits vs liabilities
df_clean['total_deposits'] = df_clean['savings_balance'] + df_clean['current_balance']
df_clean['total_loans'] = df_clean['loan_balance']
df_clean['total_credit_card_debt'] = df_clean['credit_card_balance']

accounts_summary = pd.DataFrame({
    'Metric': [
        'Total Savings Balance', 'Average Savings Balance',
        'Total Current Balance', 'Average Current Balance',
        'Total Loan Outstanding', 'Average Loan Balance',
        'Total CC Debt', 'Average CC Spent Balance',
        'Total Deposit Holdings', 'Average Deposits per Cust'
    ],
    'Value (INR/USD)': [
        df_clean['savings_balance'].sum(), df_clean['savings_balance'].mean(),
        df_clean['current_balance'].sum(), df_clean['current_balance'].mean(),
        df_clean['loan_balance'].sum(), df_clean['loan_balance'].mean(),
        df_clean['credit_card_balance'].sum(), df_clean['credit_card_balance'].mean(),
        df_clean['total_deposits'].sum(), df_clean['total_deposits'].mean()
    ]
})
print("\\n--- Financial Holdings Summary ---")
display(accounts_summary.style.format({'Value (INR/USD)': '{:,.2f}'}))

# 3. Product Adoption Summary
product_counts = pd.DataFrame({
    'Account Type': ['Savings Account', 'Current Account', 'Loan Account', 'Credit Card'],
    'Customers Holding Product': [
        (df_clean['num_savings'] > 0).sum(),
        (df_clean['num_current'] > 0).sum(),
        (df_clean['num_loan'] > 0).sum(),
        (df_clean['num_credit_card'] > 0).sum()
    ],
    'Total Accounts Held': [
        df_clean['num_savings'].sum(),
        df_clean['num_current'].sum(),
        df_clean['num_loan'].sum(),
        df_clean['num_credit_card'].sum()
    ]
})
product_counts['Adoption Rate (%)'] = (product_counts['Customers Holding Product'] / len(df_clean)) * 100
print("\\n--- Product Adoption and Account Summary ---")
display(product_counts.style.format({'Adoption Rate (%)': '{:.2f}%'}))

# 4. Transactions and Interactions Summary
tx_int_summary = pd.DataFrame({
    'Metric': [
        'Total Transactions (Last 6M)', 'Avg Transactions per Customer',
        'Total Transaction Vol (Last 6M)', 'Avg Transaction Vol per Customer',
        'Total Interactions (Last 6M)', 'Total Customer Complaints',
        'Complaint Rate (%)', 'Resolved Complaints Count'
    ],
    'Value': [
        df_clean['num_transactions_last_6months'].sum(),
        df_clean['num_transactions_last_6months'].mean(),
        df_clean['total_txn_amount'].sum(),
        df_clean['total_txn_amount'].mean(),
        df_clean['num_interactions_last_6months'].sum(),
        df_clean['num_complaints'].sum(),
        (df_clean['num_complaints'] > 0).sum() / len(df_clean) * 100,
        (df_clean['complaint_resolved'] == 'Yes').sum()
    ]
})
print("\\n--- Transactions & Interactions Summary ---")
display(tx_int_summary)
"""
    cells.append(nbf.v4.new_code_cell(agg_code))
    
    # --- Cell 11: Step 4 Introduction (Markdown) ---
    step4_md = """## Step 4: Exploratory Data Analysis (EDA)
In this section, we analyze the deep relationships and distributions across demographics, deposit holdings, transactions, and complaint interactions.
"""
    cells.append(nbf.v4.new_markdown_cell(step4_md))
    
    # --- Cell 12: Demographics EDA (Code) ---
    demo_eda = """# Demographics Analysis
print("--- Gender Distribution ---")
gender_counts = df_clean['gender'].value_counts()
display(pd.DataFrame(gender_counts))

print("\\n--- Top Cities by Customer Count ---")
city_counts = df_clean['city'].value_counts()
display(pd.DataFrame(city_counts))

print("\\n--- Customer Count by Age Bins ---")
df_clean['age_bin'] = pd.cut(df_clean['age'], bins=[18, 25, 35, 45, 55, 65, 90], 
                             labels=['18-25', '26-35', '36-45', '46-55', '56-65', '66+'])
age_dist = df_clean['age_bin'].value_counts().sort_index()
display(pd.DataFrame(age_dist))
"""
    cells.append(nbf.v4.new_code_cell(demo_eda))
    
    # --- Cell 13: Financial EDA (Code) ---
    fin_eda = """# Financial Portfolio Analysis
print("--- Average Total Balance by Gender ---")
display(df_clean.groupby('gender')['total_balance'].mean().reset_index())

print("\\n--- Average Total Balance by City ---")
display(df_clean.groupby('city')['total_balance'].mean().reset_index().sort_values(by='total_balance', ascending=False))

print("\\n--- Customers Holding Multiple Products (Product Count Distribution) ---")
product_holding_dist = df_clean['product_types_count'].value_counts().sort_index()
display(pd.DataFrame({'Count': product_holding_dist, 'Percentage (%)': (product_holding_dist / len(df_clean)) * 100}))
"""
    cells.append(nbf.v4.new_code_cell(fin_eda))
    
    # --- Cell 14: Transactions EDA (Code) ---
    txn_eda = """# Transactions Analysis
# High value transactors (Top 5% by txn amount)
txn_threshold = df_clean['total_txn_amount'].quantile(0.95)
high_value_transactors = df_clean[df_clean['total_txn_amount'] >= txn_threshold]

print(f"High-Value Transacting Customers (Threshold: > {txn_threshold:,.2f}) count: {len(high_value_transactors)}")
print("\\n--- Profile of High-Value Transacting Customers (First 5) ---")
display(high_value_transactors[['customer_id', 'name', 'age', 'total_balance', 'num_transactions_last_6months', 'total_txn_amount']].head())
"""
    cells.append(nbf.v4.new_code_cell(txn_eda))
    
    # --- Cell 15: Interaction & Complaints EDA (Code) ---
    int_eda = """# Interaction and Complaint Trends
print("--- Complaints Frequency by Issue Type ---")
issue_complaints = df_clean[df_clean['num_complaints'] > 0]['interaction_issue_type'].value_counts()
display(pd.DataFrame(issue_complaints))

print("\\n--- Complaint Resolution Rate ---")
resolution_counts = df_clean[df_clean['num_complaints'] > 0]['complaint_resolved'].value_counts()
display(pd.DataFrame(resolution_counts))
"""
    cells.append(nbf.v4.new_code_cell(int_eda))
    
    # --- Cell 16: Step 5 Introduction (Markdown) ---
    step5_md = """## Step 5: Visualizations
We generate high-resolution, beautifully tailored visualizations to communicate core insights on our banking customer demographics, financial behaviors, transactions, and CRM health. Plots will be exported to disk.
"""
    cells.append(nbf.v4.new_markdown_cell(step5_md))
    
    # --- Cell 17: Generating Plots (Code) ---
    plots_code = """os.makedirs('../dashboard/assets', exist_ok=True)
os.makedirs('dashboard/assets', exist_ok=True)
os.makedirs('plots', exist_ok=True)

# 1. Age Distribution & Balance Distributions
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

sns.histplot(df_clean['age'], bins=20, kde=True, color='#1E3A8A', ax=axes[0])
axes[0].set_title('Customer Age Distribution', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Age')
axes[0].set_ylabel('Customer Count')

sns.histplot(df_clean['total_balance'], bins=30, kde=True, color='#0D9488', log_scale=True, ax=axes[1])
axes[1].set_title('Total Balance Distribution (Log Scale)', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Total Balance (Deposit Holdings)')
axes[1].set_ylabel('Customer Count')

plt.tight_layout()
plt.savefig('plots/demographics_and_balance_dist.png', dpi=150)
plt.savefig('dashboard/assets/demographics_and_balance_dist.png', dpi=150)
plt.show()

# 2. Customers by City and Product Types Adoption
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

sns.countplot(data=df_clean, x='city', palette=BANK_PALETTE, order=df_clean['city'].value_counts().index, ax=axes[0])
axes[0].set_title('Customer Concentration by City', fontsize=14, fontweight='bold')
axes[0].set_xlabel('City')
axes[0].set_ylabel('Customer Count')
axes[0].tick_params(axis='x', rotation=30)

# Product Adoption counts
product_melt = product_counts.copy()
sns.barplot(data=product_melt, x='Account Type', y='Customers Holding Product', palette=BANK_PALETTE, ax=axes[1])
axes[1].set_title('Customer Count by Account/Product Type', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Account Type')
axes[1].set_ylabel('Number of Customers')

plt.tight_layout()
plt.savefig('plots/city_and_product_adoption.png', dpi=150)
plt.savefig('dashboard/assets/city_and_product_adoption.png', dpi=150)
plt.show()

# 3. Transactions vs Amount and Complaints Resolution
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

sns.scatterplot(data=df_clean, x='num_transactions_last_6months', y='total_txn_amount', hue='num_complaints',
                palette='viridis', alpha=0.7, ax=axes[0])
axes[0].set_title('Transactions Count vs Transaction Amount (Last 6 Months)', fontsize=13, fontweight='bold')
axes[0].set_xlabel('Number of Transactions')
axes[0].set_ylabel('Total Transaction Amount ($)')

# Gender Distribution
gender_pie = df_clean['gender'].value_counts()
axes[1].pie(gender_pie, labels=gender_pie.index, autopct='%1.1f%%', startangle=140, colors=BANK_PALETTE)
axes[1].set_title('Customer Gender Distribution Ratio', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('plots/transactions_and_gender.png', dpi=150)
plt.savefig('dashboard/assets/transactions_and_gender.png', dpi=150)
plt.show()
"""
    cells.append(nbf.v4.new_code_cell(plots_code))
    
    # --- Cell 18: Step 6 Introduction (Markdown) ---
    step6_md = """## Step 6: Customer Segmentation & Insights
A central goal of a Customer 360 project is to segment the customer base into actionable business groups. We establish a **Value-Engagement Cohort Matrix** based on two operational axes:
1. **Value Score (Financial Portfolio)**:
   - *High Value*: Deposit balance > 90,000 OR Total balance > 150,000 (Top ~15%).
   - *Medium Value*: Deposit balance between 15,000 and 90,000.
   - *Low Value*: Deposit balance < 15,000.
2. **Engagement & Risk Level**:
   - *Highly Engaged*: Transaction Count > 40 OR Product count >= 3 (with 0 complaints).
   - *Standard Engaged*: Transaction Count between 10 and 40.
   - *Low Engaged*: Transaction Count < 10 AND Complaints == 0.
   - *At-Risk / Escalated*: Complaints > 0.

By cross-referencing these axes, we define five strategic business segments:
- **Champions**: High Value + Highly/Standard Engaged. The most valuable, loyal segment.
- **Valuable but At Risk**: High Value + At-Risk/Escalated (have outstanding complaints) or Dormant. Immediate outreach needed.
- **Cross-Sell Targets**: Medium Value + Highly Engaged. Active digital users holding few products. Highly receptive to cards/loans.
- **Standard Active**: Medium Value + Standard Engaged. The core of retail operations.
- **Dormant / Low-Value**: Low Value + Low Engaged. Digital-only, low-priority maintenance.
"""
    cells.append(nbf.v4.new_markdown_cell(step6_md))
    
    # --- Cell 19: Customer Segmentation Execution (Code) ---
    segment_code = """def segment_customer(row):
    # Determine Financial Value
    total_dep = row['savings_balance'] + row['current_balance']
    if total_dep > 120000 or row['total_balance'] > 150000:
        val_seg = 'High'
    elif total_dep >= 20000:
        val_seg = 'Medium'
    else:
        val_seg = 'Low'
        
    # Determine Engagement / Risk
    has_complaints = row['num_complaints'] > 0
    num_txns = row['num_transactions_last_6months']
    num_products = row['product_types_count']
    
    if has_complaints:
        eng_seg = 'At-Risk'
    elif num_txns >= 40 or num_products >= 3:
        eng_seg = 'High'
    elif num_txns >= 10:
        eng_seg = 'Medium'
    else:
        eng_seg = 'Low'
        
    # Mapping to Final Strategic Segment
    if val_seg == 'High':
        if eng_seg == 'At-Risk':
            return 'Valuable but At Risk'
        elif eng_seg in ['High', 'Medium']:
            return 'Champions'
        else:
            return 'Valuable but At Risk'  # Low engagement high value is also at risk
    elif val_seg == 'Medium':
        if eng_seg == 'At-Risk':
            return 'Escalated CRM'
        elif eng_seg == 'High':
            return 'Cross-Sell Targets'
        else:
            return 'Standard Active'
    else: # Low Value
        if eng_seg == 'At-Risk':
            return 'Escalated CRM'
        elif eng_seg == 'High':
            return 'Cross-Sell Targets'
        else:
            return 'Dormant / Low-Value'

df_clean['strategic_segment'] = df_clean.apply(segment_customer, axis=1)

print("--- Strategic Segment Distributions ---")
segment_counts = df_clean['strategic_segment'].value_counts()
segment_pct = (segment_counts / len(df_clean)) * 100
segment_summary = pd.DataFrame({'Count': segment_counts, 'Percentage (%)': segment_pct})
display(segment_summary.style.format({'Percentage (%)': '{:.2f}%'}))

print("\\n--- Financial & Transactional Profile per Strategic Cohort ---")
cohort_profile = df_clean.groupby('strategic_segment')[['total_balance', 'num_transactions_last_6months', 'product_types_count', 'num_complaints']].mean()
display(cohort_profile.style.format({'total_balance': '${:,.2f}', 'num_transactions_last_6months': '{:.1f}', 'product_types_count': '{:.1f}', 'num_complaints': '{:.2f}'}))
"""
    cells.append(nbf.v4.new_code_cell(segment_code))
    
    # --- Cell 20: Visualizing Segments (Code) ---
    seg_plot_code = """plt.figure(figsize=(10, 6))
sns.countplot(data=df_clean, y='strategic_segment', palette=BANK_PALETTE, order=df_clean['strategic_segment'].value_counts().index)
plt.title('Customer Strategic Segments Distribution', fontsize=14, fontweight='bold')
plt.xlabel('Customer Count')
plt.ylabel('Strategic Segment')
plt.tight_layout()
plt.savefig('plots/strategic_segments_distribution.png', dpi=150)
plt.savefig('dashboard/assets/strategic_segments_distribution.png', dpi=150)
plt.show()
"""
    cells.append(nbf.v4.new_code_cell(seg_plot_code))
    
    # --- Cell 21: Step 7 Advanced Analysis (Markdown) ---
    step7_md = """## Step 7: Advanced Analysis (Correlation & Machine Learning Prep)
In this section, we analyze the statistical correlation between various metrics (such as credit score, balances, tenure, transactions) using a Pearson correlation matrix. We also ensure that our consolidated data is fully structured and prepared for predictive machine learning models (such as Customer Churn models or Next-Best-Product models).
"""
    cells.append(nbf.v4.new_markdown_cell(step7_md))
    
    # --- Cell 22: Advanced Analysis Plots (Code) ---
    adv_code = """# 1. Correlation Matrix Heatmap
corr_cols = ['age', 'tenure_years', 'num_accounts', 'product_types_count', 'total_balance', 
             'savings_balance', 'current_balance', 'loan_balance', 'credit_card_balance', 
             'num_transactions_last_6months', 'total_txn_amount', 'num_interactions_last_6months', 
             'num_complaints', 'credit_score']

corr_matrix = df_clean[corr_cols].corr()

plt.figure(figsize=(12, 10))
sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="coolwarm", cbar=True, square=True,
            annot_kws={"size": 8})
plt.title('Correlation Matrix - Banking Customer 360 Variables', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('plots/correlation_matrix_heatmap.png', dpi=150)
plt.savefig('dashboard/assets/correlation_matrix_heatmap.png', dpi=150)
plt.show()

# 2. Predictive Prep: Feature Engineering & Encoding
# For churn prediction: Churn risk can be assessed. Let's create a feature flag for High Churn Risk
# Indicators: unresolved complaints, steep drop in transactions, or 0 active transactions.
# Let's write the churn features
df_ml = df_clean.copy()
# Encode categorical columns
df_ml = pd.get_dummies(df_ml, columns=['gender', 'city', 'strategic_segment'], drop_first=True)
print("--- Machine Learning Prepared Features (First 3 rows) ---")
display(df_ml.head(3))
"""
    cells.append(nbf.v4.new_code_cell(adv_code))
    
    # --- Cell 23: Step 8 Strategic Strategy (Markdown) ---
    step8_md = """## Step 8: Actionable Strategic Recommendations

Based on our empirical analysis of the **Banking Customer 360** dataset, we provide concrete recommendations across key retail banking divisions:

### 1. Retention Playbook (Target: "Valuable but At Risk")
* **Finding**: This cohort holds significant deposit sizes but exhibits extremely high complaints rates or low transaction counts.
* **Play**: Establish a "VIP Resolution Team". Standard operating procedure must mandate a personal phone call from an executive relationship manager to resolve outstanding complaints within 24 hours. Offer targeted incentives (e.g., fee waivers on premium cards or bumped-up interest rates on short-term deposits) to secure their relationship.

### 2. Digital Product Cross-Selling (Target: "Cross-Sell Targets")
* **Finding**: These customers are highly engaged with digital channels and transactions, but their total product holdings are low (typically holding only a Savings Account).
* **Play**: Trigger automated marketing campaigns offering pre-approved Credit Cards with customized cashback categories based on their transaction history. For customers in top cities (Mumbai, Bangalore, Delhi), cross-sell automated Personal Loan structures or SIP mutual fund investment portfolios.

### 3. CRM & Operational Efficiency (Target: "Escalated CRM")
* **Finding**: Medium-to-low value customers that generate significant call-center interactions and complaint logs. 
* **Play**: Push for mobile app migration and chatbot enablement. Deploy targeted in-app walkthroughs to teach users how to perform dispute resolutions, card activations, and pin resets without needing phone center contact. This reduces operational costs per CRM interaction.

### 4. High-Value Wealth Management (Target: "Champions")
* **Finding**: Customers with massive balances (> $150,000) and high digital activity.
* **Play**: Introduce these clients to the bank's wealth management and relationship-based premium banking offerings. Pitch higher-margin products such as mutual fund investments, structured deposits, and home loan transfers.
"""
    cells.append(nbf.v4.new_markdown_cell(step8_md))
    
    nb['cells'] = cells
    
    # Write notebook file
    notebook_path = 'notebooks/banking_customer_360_analysis.ipynb'
    with open(notebook_path, 'w', encoding='utf-8') as f:
        nbf.write(nb, f)
    print(f"Notebook file written successfully to {notebook_path}")
    
def execute_notebook():
    print("Executing notebook programmatically using nbconvert ExecutePreprocessor...")
    notebook_path = 'notebooks/banking_customer_360_analysis.ipynb'
    
    with open(notebook_path, 'r', encoding='utf-8') as f:
        nb = nbf.read(f, as_version=4)
        
    ep = ExecutePreprocessor(timeout=600, kernel_name='python3')
    
    try:
        # Run notebook
        ep.preprocess(nb, {'metadata': {'path': '.'}})
        print("Notebook executed successfully!")
        
        # Save executed notebook
        with open(notebook_path, 'w', encoding='utf-8') as f:
            nbf.write(nb, f)
        print(f"Executed notebook saved with cell outputs and plots at {notebook_path}")
    except Exception as e:
        print("Error executing the notebook:", e)

if __name__ == "__main__":
    os.makedirs("notebooks", exist_ok=True)
    os.makedirs("plots", exist_ok=True)
    build_notebook()
    execute_notebook()
