import os
import json
import pandas as pd

def export_to_dashboard_js():
    clean_csv_path = 'data/cleaned_customer_360.csv'
    if not os.path.exists(clean_csv_path):
        clean_csv_path = '../data/cleaned_customer_360.csv'
        
    if not os.path.exists(clean_csv_path):
        print("Error: Cleaned dataset not found!")
        return
        
    df = pd.read_csv(clean_csv_path)
    
    # Standardize columns and datatypes
    # For dates, convert to string
    if 'last_transaction_date' in df.columns:
        df['last_transaction_date'] = df['last_transaction_date'].astype(str).replace('NaT', 'Inactive')
        
    # Convert dataframe to dict list
    records = df.to_dict(orient='records')
    
    os.makedirs('dashboard', exist_ok=True)
    os.makedirs('../dashboard', exist_ok=True)
    
    js_content = f"// Consolidated Cleaned Banking Customer 360 Dataset\nconst bankingData = {json.dumps(records, indent=2)};\n"
    
    # Save to dashboard paths
    with open('dashboard/data.js', 'w', encoding='utf-8') as f:
        f.write(js_content)
    if os.path.exists('../dashboard'):
        with open('../dashboard/data.js', 'w', encoding='utf-8') as f:
            f.write(js_content)
            
    print(f"Successfully exported {len(records)} records to dashboard/data.js for high-fidelity interactive dashboard.")

if __name__ == "__main__":
    export_to_dashboard_js()
