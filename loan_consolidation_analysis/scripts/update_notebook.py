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
        "combined_principal = private_base.principal + in1_share.principal + in2_share.principal + consolidation_fee\n",
        "\n",
        "# Interest Rate Toggle for Scenarios B & C\n",
        "consolidated_rate = 0.0484\n"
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
        "# S_B: Consolidated 30y using Toggle Rate\n",
        "loan_b = Loan(\"Scenario B\", combined_principal, consolidated_rate, 30, sim_start, 12, 60)\n",
        "df_b = loan_b.generate_schedule().set_index('Date')\n",
        "b_annuity = get_s(df_b, 'Total_Payment')\n",
        "b_interest = get_s(df_b, 'Interest')\n",
        "\n",
        "# S_C: Consolidated Fixed Annuity (Same as S_A Start) using Toggle Rate\n",
        "# Fix: Subtract fee from target total to get the required fixed payment part\n",
        "loan_c = Loan(\"Scenario C\", combined_principal, consolidated_rate, 100, sim_start, 12, 60, fixed_payment=33943.31-60)\n",
        "df_c = loan_c.generate_schedule().set_index('Date')\n",
        "c_annuity = get_s(df_c, 'Total_Payment')\n",
        "c_interest = get_s(df_c, 'Interest')\n",
        "\n",
        "# Master DF\n",
        "df_master = pd.DataFrame({\n",
        "    'a_annuity': a_annuity, 'b_annuity': b_annuity, 'c_annuity': c_annuity,\n",
        "    'a_interest': a_interest, 'b_interest': b_interest, 'c_interest': c_interest,\n",
        "    'diff_c_a_interest': c_interest - a_interest\n",
        "}, index=all_dates)\n",
        "df_master.index.name = 'Date'\n",
        "df_master = df_master.reset_index()\n",
        "\n",
        "# Display\n",
        "cols_order = ['Date', 'a_annuity', 'b_annuity', 'c_annuity', 'a_interest', 'b_interest', 'c_interest', 'diff_c_a_interest']\n",
        "print(\"Master Schedule (First 12 months):\")\n",
        "with pd.option_context('display.max_columns', None):\n",
        "    display(df_master[cols_order].head(12))\n"
    ]
    
    # Cell 6: Summary & Felleskost
    source_summary = [
        "# 1. Annual Aggregation\n",
        "# Ensure Date is datetime for resampling\n",
        "df_master['Date'] = pd.to_datetime(df_master['Date'])\n",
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
        "    'Scenario': ['A (Status Quo)', 'B (30y Fixed)', 'C (Fixed Annuity)'],\n",
        "    'Annuity (mo)': [a_annuity.iloc[0], b_annuity.iloc[0], c_annuity.iloc[0]],\n",
        "    'Total Interest': [a_interest.sum(), b_interest.sum(), c_interest.sum()],\n",
        "    'IRR (effektiv rente) -> lavere = bedre': [irr_a, irr_b, irr_c],\n",
        "    'Duration (Y)': [len(df_priv)/12, len(df_b)/12, len(df_c)/12]\n",
        "})\n",
        "print(\"Summary Statistics:\")\n",
        "display(summary)\n",
        "\n",
        "# 3. Felleskostnader Analysis\n",
        "felleskost_base = 5364\n",
        "in_payment_a = 1905.73 + 901.58 # Status Quo IN payments\n",
        "\n",
        "fk_table = pd.DataFrame({\n",
        "    'Item': ['Månedlig annuitet (Bank)', 'Felleskostnader', 'Totalt'],\n",
        "    'Scenario A': [31136, felleskost_base + in_payment_a, 31136 + felleskost_base + in_payment_a],\n",
        "    'Scenario B': [b_annuity.iloc[0], felleskost_base, b_annuity.iloc[0] + felleskost_base],\n",
        "    'Scenario C': [c_annuity.iloc[0], felleskost_base, c_annuity.iloc[0] + felleskost_base],\n"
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

    # Cell 7: Investment Analysis
    source_investment = [
        "# 4. Investment vs Repayment Analysis (ASK vs Mortgage)\\n",
        "import ipywidgets as widgets\n",
        "import matplotlib.pyplot as plt\n",
        "import matplotlib.ticker as ticker\n",
        "from IPython.display import display, clear_output\n",
        "import numpy as np\n",
        "\n",
        "# Constants / Defaults\n",
        "TAX_RATE_GAINS = 0.3784 # 2024 ASK Rule\n",
        "TAX_DEDUCTION_DEBT = 0.22\n",
        "\n",
        "def calculate_ask_balance(years, deposit_lump, monthly_deposit, gross_return, fee, shielding_rate):\n",
        "    # Returns arrays for Net Wealth and available Liquidity (after tax)\n",
        "    n_months = int(years * 12)\n",
        "    monthly_rate = (1 + gross_return - fee)**(1/12) - 1\n",
        "    monthly_shield_rate = (1 + shielding_rate)**(1/12) - 1\n",
        "    \n",
        "    balance = 0\n",
        "    total_deposited = 0\n",
        "    unused_shielding = 0\n",
        "    \n",
        "    balances = []\n",
        "    \n",
        "    # Initial Lump Sum\n",
        "    balance += deposit_lump\n",
        "    total_deposited += deposit_lump\n",
        "    \n",
        "    for m in range(n_months):\n",
        "        # Shielding Accumulation (on cost basis)\n",
        "        # Simplified: Shielding based on opening cost basis\n",
        "        unused_shielding += total_deposited * monthly_shield_rate\n",
        "        \n",
        "        # Growth\n",
        "        balance *= (1 + monthly_rate)\n",
        "        \n",
        "        # Monthly Deposit\n",
        "        balance += monthly_deposit\n",
        "        total_deposited += monthly_deposit\n",
        "        \n",
        "        balances.append(balance)\n",
        "        \n",
        "    balances = np.array(balances)\n",
        "    if len(balances) == 0: return np.array([]), np.array([]), np.array([])\n",
        "    \n",
        "    # Correct total_deposited vector for plotting\n",
        "    dep_vector = np.linspace(deposit_lump + monthly_deposit, total_deposited, n_months)\n",
        "    gain = balances - dep_vector\n",
        "    \n",
        "    taxable_gain = np.maximum(0, gain - unused_shielding) \n",
        "    tax = taxable_gain * TAX_RATE_GAINS\n",
        "    net_val = balances - tax\n",
        "    \n",
        "    return balances, net_val, dep_vector\n",
        "\n",
        "def calculate_loan_savings(years, lump_paydown, monthly_extra, interest_rate):\n",
        "    # Returns array of Wealth Increase (Debt Reduced) + Accumulated Interest Saved (Net Tax)\n",
        "    n_months = int(years * 12)\n",
        "    monthly_r = (1 + interest_rate)**(1/12) - 1\n",
        "    \n",
        "    # We simulate a 'Savings Account' equivalent to the loan\n",
        "    # The 'Return' is the after-tax interest saved.\n",
        "    effective_rate_net = interest_rate * (1 - TAX_DEDUCTION_DEBT)\n",
        "    monthly_r_net = (1 + effective_rate_net)**(1/12) - 1\n",
        "    \n",
        "    balance = 0\n",
        "    balance += lump_paydown\n",
        "    \n",
        "    balances = []\n",
        "    for m in range(n_months):\n",
        "        balance *= (1 + monthly_r_net)\n",
        "        balance += monthly_extra\n",
        "        balances.append(balance)\n",
        "        \n",
        "    return np.array(balances)\n",
        "\n",
        "def plot_comparison(lump_sum, monthly_surplus, years, fund_return, fees, shielding, loan_rate):\n",
        "    months = np.arange(1, years*12 + 1) / 12\n",
        "    if len(months) == 0: return\n",
        "    \n",
        "    # Data\n",
        "    ask_gross, ask_net, ask_invested = calculate_ask_balance(years, lump_sum, monthly_surplus, fund_return/100, fees/100, shielding/100)\n",
        "    loan_val = calculate_loan_savings(years, lump_sum, monthly_surplus, loan_rate/100)\n",
        "    \n",
        "    # Plotting\n",
        "    plt.close('all')\n",
        "    fig, ax = plt.subplots(figsize=(10, 6))\n",
        "    \n",
        "    ax.plot(months, ask_net, label='ASK Investment (Net after Tax)', color='green', linewidth=2)\n",
        "    ax.plot(months, loan_val, label='Loan Repayment (Net Wealth Effect)', color='blue', linewidth=2)\n",
        "    ax.plot(months, ask_invested, label='Total Invested Capital', color='gray', linestyle=':', alpha=0.7)\n",
        "    \n",
        "    ax.set_title(f'Investment vs Debt Repayment ({years} Years)')\n",
        "    ax.set_xlabel('Years')\n",
        "    ax.set_ylabel('Net Wealth (NOK)')\n",
        "    ax.legend()\n",
        "    ax.grid(True, alpha=0.3)\n",
        "    \n",
        "    # Format Y Axis\n",
        "    ax.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'))\n",
        "    \n",
        "    display(fig)\n",
        "    plt.close(fig)\n",
        "    \n",
        "    # Stats\n",
        "    final_ask = ask_net[-1] if len(ask_net) > 0 else 0\n",
        "    final_loan = loan_val[-1] if len(loan_val) > 0 else 0\n",
        "    diff = final_ask - final_loan\n",
        "    \n",
        "    print(f\"--- Results after {years} Years ---\")\n",
        "    print(f\"Strategy A (ASK Net Value): {final_ask:,.0f} kr\")\n",
        "    print(f\"Strategy B (Loan Paydown):  {final_loan:,.0f} kr\")\n",
        "    print(f\"Difference (A - B):         {diff:,.0f} kr\")\n",
        "    if diff > 0:\n",
        "        print(\"Conclusion: Investing is more profitable (✅ Winner).\")\n",
        "    else:\n",
        "        print(\"Conclusion: Paying down debt is more profitable (✅ Winner).\")\n",
        "\n",
        "# Widgets\n",
        "style = {'description_width': 'initial'}\n",
        "w_lump = widgets.FloatSlider(value=100000, min=0, max=1000000, step=10000, description='Lump Sum (NOK)', style=style)\n",
        "w_monthly = widgets.FloatSlider(value=5000, min=0, max=20000, step=500, description='Monthly Surplus (NOK)', style=style)\n",
        "w_return = widgets.FloatSlider(value=8.0, min=0, max=15, step=0.5, description='Fund Return (%)', style=style)\n",
        "w_fee = widgets.FloatSlider(value=0.2, min=0, max=2.0, step=0.1, description='Fee (%)', style=style)\n",
        "w_loan = widgets.FloatSlider(value=4.84, min=2, max=10, step=0.1, description='Nominal Loan interest Rate (%)', style=style)\n",
        "w_years = widgets.IntSlider(value=10, min=1, max=30, description='Horizon (Years)', style=style)\n",
        "\n",
        "ui = widgets.VBox([w_lump, w_monthly, w_return, w_fee, w_loan, w_years])\n",
        "out = widgets.Output()\n",
        "\n",
        "def on_change(change):\n",
        "    with out:\n",
        "        clear_output(wait=True)\n",
        "        plot_comparison(\n",
        "            w_lump.value, w_monthly.value, w_years.value, \n",
        "            w_return.value, w_fee.value, 3.5, w_loan.value\n",
        "        )\n",
        "\n",
        "w_lump.observe(on_change, names='value')\n",
        "w_monthly.observe(on_change, names='value')\n",
        "w_return.observe(on_change, names='value')\n",
        "w_fee.observe(on_change, names='value')\n",
        "w_loan.observe(on_change, names='value')\n",
        "w_years.observe(on_change, names='value')\n",
        "\n",
        "on_change(None)\n",
        "display(ui, out)\n"
    ]
    
    # Check if last cell is the investment analysis (heuristic)
    if len(cells) > 7 and cells[-1]['source'] and "Investment" in cells[-1]['source'][0]:
        cells[-1]['source'] = source_investment
        cells[-1]['outputs'] = []
        cells[-1]['execution_count'] = None
    else:
        new_cell = {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": source_investment
        }
        cells.append(new_cell)

    # Cell 0: Scenario Descriptions
    source_scenarios = [
        "# Loan Consolidation Analysis\n",
        "\n",
        "This notebook provides decision support for consolidating housing cooperative loans into a private mortgage.\n",
        "\n",
        "## 1. Goal\n",
        "Evaluate four scenarios comparing the Status Quo against Consolidation options:\n",
        "\n",
        "### 1.1. Scenario Descriptions\n",
        "1.  **Scenario A (Status Quo)**: \n",
        "    -   Keep **Private Loan** (4.90%) and **IN Loans** (5.19%) separate.\n",
        "    -   Value: **Existing structure**.\n",
        "    -   Total Monthly Payment: **~33 943 kr**.\n",
        "\n",
        "2.  **Scenario B (Consolidated - Increased laon duration to 30 Years)**:\n",
        "    -   Consolidate IN1 + IN2 into the Private Loan + **5 000 kr fee**.\n",
        "    -   New Terms: **30 Years**, **4.84%** Nominal Rate.\n",
        "    -   Goal: Improve liquidity (lower monthly payment).\n",
        "    -   Target Annuity: **~32 740 kr**.\n",
        "\n",
        "3.  **Scenario C (Consolidated - Total monthly payment is fixed at today's rate)**:\n",
        "    -   Consolidate as in B (4.84%), but **maintain the Status Quo monthly payment** (33 943 kr).\n",
        "    -   Goal: Pay down debt faster (Wealth accumulation).\n"
    ]
    cells[0]['source'] = source_scenarios
    
    with open(NOTEBOOK_PATH, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=4)
        
    print("Notebook updated successfully.")

if __name__ == "__main__":
    update_notebook()
