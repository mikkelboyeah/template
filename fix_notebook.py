import json
import os

notebook_path = r'c:\Users\mikkel.ahlgren\.code\revolut_notion\loan_consolidation_analysis\notebooks\loan_analysis.ipynb'

with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

target_line = "    df_f = pd.DataFrame(flows, columns=['D','A']).set_index('D').resample('MS').A.sum().fillna(0)\n"
replacement_line = "    df_f = pd.DataFrame(flows, columns=['D','A']).assign(D=lambda x: pd.to_datetime(x.D)).set_index('D').resample('MS').A.sum().fillna(0)\n"

found = False
for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        new_source = []
        for line in cell['source']:
            if line == target_line:
                new_source.append(replacement_line)
                found = True
            else:
                new_source.append(line)
        cell['source'] = new_source

if found:
    with open(notebook_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=4)
    print("Notebook fixed successfully.")
else:
    print("Target line not found.")
