import json
import os

notebook_path = r'c:\Users\mikkel.ahlgren\.gemini\antigravity\scratch\sandbox\loan_consolidation_analysis\notebooks\loan_analysis.ipynb'

with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Define the new cell source
new_cell_source = [
    "# 5. Cash Flow Comparison Data\n",
    "# Create monthly view of cash flows\n",
    "def make_monthly(df, col_name, date_resample=True):\n",
    "    df = df.copy()\n",
    "    df['Date'] = pd.to_datetime(df['Date'])\n",
    "    # Resample to Month Start to align varying payment dates\n",
    "    if date_resample:\n",
    "        df = df.set_index('Date').resample('MS')['Total_Payment'].sum().reset_index()\n",
    "    df = df.rename(columns={'Total_Payment': col_name})\n",
    "    return df\n",
    "\n",
    "cf_in1 = make_monthly(df_in1, 'S1_IN1')\n",
    "cf_in2 = make_monthly(df_in2, 'S1_IN2')\n",
    "cf_pr = make_monthly(df_pr, 'S1_Private')\n",
    "cf_s3 = make_monthly(df_s3, 'S3_Consolidated')\n",
    "\n",
    "# Merge S1 components\n",
    "cf_s1 = pd.merge(cf_pr, cf_in1, on='Date', how='left').fillna(0)\n",
    "cf_s1 = pd.merge(cf_s1, cf_in2, on='Date', how='left').fillna(0)\n",
    "cf_s1['S1_Total'] = cf_s1['S1_IN1'] + cf_s1['S1_IN2'] + cf_s1['S1_Private']\n",
    "\n",
    "# Merge S3\n",
    "cf_final = pd.merge(cf_s1, cf_s3, on='Date', how='left').fillna(0)\n",
    "cf_final = cf_final[['Date', 'S1_IN1', 'S1_IN2', 'S1_Private', 'S1_Total', 'S3_Consolidated']]\n",
    "\n",
    "print(\"Monthly Cash Flow Comparison (First 24 Months):\")\n",
    "display(cf_final.head(24))"
]

new_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": new_cell_source
}

# Append before the last markdown cell (Findings)
nb['cells'].insert(len(nb['cells']) - 1, new_cell)

with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=4)
print("Added Cash Flow Table cell successfully.")
