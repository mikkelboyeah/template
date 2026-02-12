import json
import os

notebook_path = r'c:\Users\mikke\code\sandbox\loan_consolidation_analysis\notebooks\loan_analysis.ipynb'

with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# The Updated Code Content including S3
new_code_source = [
    "# 5. Cash Flow Analysis & Visualization\n",
    "\n",
    "def generate_monthly_cf(df, label, smooth=False):\n",
    "    \"\"\"\n",
    "    Aggregates loan schedule to monthly cash flows.\n",
    "    Args:\n",
    "        df: Loan schedule DataFrame having 'Date', 'Total_Payment', 'Interest', 'Amortization', 'Fee'\n",
    "        label: Prefix for columns (e.g. 'IN1')\n",
    "        smooth: If True, spreads quarterly payments evenly over 3 months (Budget View).\n",
    "                If False, shows payments on actual dates (Liquidity View).\n",
    "    \"\"\"\n",
    "    df = df.copy()\n",
    "    df['Date'] = pd.to_datetime(df['Date'])\n",
    "    df = df.set_index('Date')\n",
    "    \n",
    "    cols = ['Total_Payment', 'Interest', 'Amortization', 'Fee']\n",
    "    # Filter cols that exist\n",
    "    cols = [c for c in cols if c in df.columns]\n",
    "    \n",
    "    if smooth:\n",
    "        # Budget View: Spread payments forward\n",
    "        # Heuristic: Check frequency of input\n",
    "        freq_days = df.index.to_series().diff().mean().days\n",
    "        if freq_days > 40: # It's likely Quarterly (approx 90 days)\n",
    "             df_m = df[cols].resample('MS').ffill(limit=2) / 3\n",
    "        else:\n",
    "             df_m = df[cols].resample('MS').sum()\n",
    "    else:\n",
    "        # Liquidity View: Strict sum\n",
    "        df_m = df[cols].resample('MS').sum()\n",
    "    \n",
    "    # Rename columns\n",
    "    df_m.columns = [f\"{label}_{c}\" for c in df_m.columns]\n",
    "    return df_m.reset_index()\n",
    "\n",
    "# Generate Monthly DataFrames (Budget View)\n",
    "cf_in1 = generate_monthly_cf(in1_share.generate_schedule(), 'IN1', smooth=True)\n",
    "cf_in2 = generate_monthly_cf(in2_share.generate_schedule(), 'IN2', smooth=True)\n",
    "cf_prv = generate_monthly_cf(df_val, 'Private', smooth=True)\n",
    "cf_s3  = generate_monthly_cf(df_s3,  'S3', smooth=True)\n",
    "\n",
    "# Merge for Scenario 1\n",
    "df_final = pd.merge(cf_prv, cf_in1, on='Date', how='outer') \\\n",
    "             .merge(cf_in2, on='Date', how='outer') \\\n",
    "             .merge(cf_s3,  on='Date', how='outer').fillna(0)\n",
    "\n",
    "# Calculate Aggregates for S1\n",
    "df_final['S1_Total_Payment'] = df_final['Private_Total_Payment'] + df_final['IN1_Total_Payment'] + df_final['IN2_Total_Payment']\n",
    "df_final['S1_Total_Interest'] = df_final['Private_Interest'] + df_final['IN1_Interest'] + df_final['IN2_Interest']\n",
    "\n",
    "print(\"Cash Flow Comparison (Budget View - Smoothed Quarterly):\")\n",
    "# First column is S3_Total_Payment as requested, then Date, then S1_Total\n",
    "select_cols = ['S3_Total_Payment', 'Date', 'S1_Total_Payment', \n",
    "               'S1_Total_Interest', \n",
    "               'Private_Total_Payment', 'IN1_Total_Payment', 'IN2_Total_Payment']\n",
    "\n",
    "display(df_final[select_cols].head(12))"
]

# Find the cell to update
found = False
for cell in nb['cells']:
    if cell['cell_type'] == 'code' and len(cell['source']) > 0:
        if "# 5. Cash Flow Analysis & Visualization" in cell['source'][0]:
            cell['source'] = new_code_source
            found = True
            break

if not found:
    print("Could not find the target cell to update!")
    exit(1)

with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=4)
    
print("Notebook updated with S3 data successfully.")
