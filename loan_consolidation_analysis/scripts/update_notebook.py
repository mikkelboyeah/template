import json
import os

NOTEBOOK_PATH = "loan_consolidation_analysis/notebooks/loan_analysis.ipynb"

def update_notebook():
    with open(NOTEBOOK_PATH, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    cells = nb['cells']
    
    # Define new source code strings
    # Cell 3: Initialization
    source_init = [
        "sim_start = date(2026, 1, 1)\n",
        "\n",
        "# Scenario A: Status Quo\n",
        "# Private Loan (Unchanged)\n",
        "private_base = Loan(\"Private\", 5752781, 0.049, 25, sim_start, 12, 60, fixed_payment=31136-60)\n",
        "\n",
        "# IN Loans (Updated Feb 2026)\n",
        "# IN1: 295,816 kr. Monthly Deductible: 620.83, Interest: 1284.90 -> Total: 1905.73\n",
        "in1_share = Loan(\"IN1\", 295816, 0.0519, 21.75, sim_start, 12, 0, fixed_payment=620.83+1284.90)\n",
        "\n",
        "# IN2: 122,060 kr. Monthly Deductible: 370.42, Interest: 531.16 -> Total: 901.58\n",
        "in2_share = Loan(\"IN2\", 122060, 0.0519, 17.25, sim_start, 12, 0, fixed_payment=370.42+531.16)\n",
        "\n",
        "# Consolidation Parameters\n",
        "consolidation_fee = 5000\n",
        "# Fee is added to principal for consolidated scenarios\n",
        "combined_principal = private_base.principal + in1_share.principal + in2_share.principal + consolidation_fee\n"
    ]
    
    # Cell 4: Master DF Logic
    source_master = [
        "# --- Generate Schedules ---\n",
        "\n",
        "# Scenario A: Status Quo\n",
        "df_priv = private_base.generate_schedule().set_index('Date')\n",
        "df_in1 = in1_share.generate_schedule().set_index('Date')\n",
        "df_in2 = in2_share.generate_schedule().set_index('Date')\n",
        "\n",
        "# Align dates\n",
        "all_dates = df_priv.index.union(df_in1.index).union(df_in2.index).sort_values()\n",
        "\n",
        "# Helper to get series aligned\n",
        "def get_s(df, col): return df[col].reindex(all_dates).fillna(0)\n",
        "\n",
        "# S_A\n",
        "a_annuity = get_s(df_priv, 'Total_Payment') + get_s(df_in1, 'Total_Payment') + get_s(df_in2, 'Total_Payment')\n",
        "a_interest = get_s(df_priv, 'Interest') + get_s(df_in1, 'Interest') + get_s(df_in2, 'Interest')\n",
        "\n",
        "# S_B: Consolidated 30y, 4.84%\n",
        "loan_b = Loan(\"Scenario B\", combined_principal, 0.0484, 30, sim_start, 12, 60)\n",
        "df_b = loan_b.generate_schedule().set_index('Date')\n",
        "b_annuity = get_s(df_b, 'Total_Payment')\n",
        "b_interest = get_s(df_b, 'Interest')\n",
        "\n",
        "# S_C: Consolidated Fixed Annuity (Same as S_A Start)\n",
        "loan_c = Loan(\"Scenario C\", combined_principal, 0.0484, 100, sim_start, 12, 60, fixed_payment=33943.31)\n",
        "df_c = loan_c.generate_schedule().set_index('Date')\n",
        "c_annuity = get_s(df_c, 'Total_Payment')\n",
        "c_interest = get_s(df_c, 'Interest')\n",
        "\n",
        "# S_D: Impossible (Rate too low to match IRR). Placeholder.\n",
        "d_annuity = pd.Series(float('nan'), index=all_dates)\n",
        "d_interest = pd.Series(float('nan'), index=all_dates)\n",
        "\n",
        "# Master DF\n",
        "df_master = pd.DataFrame({\n",
        "    'a_annuity': a_annuity, 'b_annuity': b_annuity, 'c_annuity': c_annuity, 'd_annuity': d_annuity,\n",
        "    'a_interest': a_interest, 'b_interest': b_interest, 'c_interest': c_interest, 'd_interest': d_interest\n",
        "}, index=all_dates)\n",
        "df_master.index.name = 'Date'\n",
        "df_master = df_master.reset_index()\n",
        "\n",
        "# Display\n",
        "cols_order = ['Date', 'a_annuity', 'b_annuity', 'c_annuity', 'd_annuity', 'a_interest', 'b_interest', 'c_interest', 'd_interest']\n",
        "print(\"Master Schedule (First 12 months):\")\n",
        "with pd.option_context('display.max_columns', None):\n",
        "    display(df_master[cols_order].head(12))\n"
    ]
    
    # Cell 6: Summary & Felleskost
    source_summary = [
        "# 1. Annual Aggregation\n",
        "df_annual = df_master.set_index('Date')[cols_order[1:]].resample('YE').sum().reset_index()\n",
        "print(\"Annual Aggregation:\")\n",
        "display(df_annual.head())\n",
        "\n",
        "# 2. Summary\n",
        "def get_irr(annuities, principal):\n",
        "    cf = [-x for x in annuities if not pd.isna(x)]\n",
        "    cf.insert(0, principal)\n",
        "    return (1 + npf.irr(cf))**12 - 1\n",
        "\n",
        "# Current Debt for IRR comparision (Status Quo Principal)\n",
        "current_debt = 5752781 + 295816 + 122060 \n",
        "\n",
        "irr_a = get_irr(a_annuity, current_debt)\n",
        "irr_b = get_irr(b_annuity, current_debt)\n",
        "irr_c = get_irr(c_annuity, current_debt)\n",
        "\n",
        "summary = pd.DataFrame({\n",
        "    'Scenario': ['A (Status Quo)', 'B (30y Fixed)', 'C (Fixed Annuity)', 'D (Match IRR)'],\n",
        "    'Annuity (mo)': [a_annuity.iloc[0], b_annuity.iloc[0], c_annuity.iloc[0], float('nan')],\n",
        "    'Total Interest': [a_interest.sum(), b_interest.sum(), c_interest.sum(), float('nan')],\n",
        "    'IRR': [irr_a, irr_b, irr_c, float('nan')],\n",
        "    'Duration (Y)': [len(df_priv)/12, len(df_b)/12, len(df_c)/12, float('nan')]\n",
        "})\n",
        "print(\"Summary Statistics:\")\n",
        "display(summary)\n",
        "\n",
        "# 3. Felleskostnader Analysis\n",
        "felleskost_base = 5364\n",
        "in_payment_a = 1905.73 + 901.58 # Status Quo IN payments\n",
        "\n",
        "fk_table = pd.DataFrame({\n",
        "    'Item': ['Annuitet (Bank)', 'Felleskostnader', 'Totalt'],\n",
        "    'Scenario A': [31136, felleskost_base + in_payment_a, 31136 + felleskost_base + in_payment_a],\n",
        "    'Scenario B': [b_annuity.iloc[0], felleskost_base, b_annuity.iloc[0] + felleskost_base],\n",
        "    'Scenario C': [c_annuity.iloc[0], felleskost_base, c_annuity.iloc[0] + felleskost_base],\n",
        "    'Scenario D': [float('nan'), felleskost_base, float('nan')]\n",
        "})\n",
        "print(\"Felleskostnader Matrix (Monthly):\")\n",
        "display(fk_table)\n"
    ]
    
    # Update Cells
    # Cell 3 (Index 3)
    cells[3]['source'] = source_init
    # Clear outputs
    cells[3]['outputs'] = []
    cells[3]['execution_count'] = None
    
    # Cell 4 (Index 4)
    cells[4]['source'] = source_master
    cells[4]['outputs'] = []
    cells[4]['execution_count'] = None
    
    # Cell 6 (Index 6)
    cells[6]['source'] = source_summary
    cells[6]['outputs'] = []
    cells[6]['execution_count'] = None
    
    with open(NOTEBOOK_PATH, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=4)
        
    print("Notebook updated successfully.")

if __name__ == "__main__":
    update_notebook()
