import os
import re
import pandas as pd

def extract_metrics_to_excel():
    clarifications_dir = 'clarifications'
    raw_data = []

    if not os.path.exists(clarifications_dir):
        print(f"❌ Error: The directory '{clarifications_dir}' was not found.")
        return

    print("🔍 Mining the Markdown reports...")
    for subfolder in sorted(os.listdir(clarifications_dir)):
        subfolder_path = os.path.join(clarifications_dir, subfolder)
        if not os.path.isdir(subfolder_path):
            continue

        for file in sorted(os.listdir(subfolder_path)):
            if not file.endswith('.md'):
                continue

            file_path = os.path.join(subfolder_path, file)
            with open(file_path, encoding='utf-8') as f:
                content = f.read()

            # Exact mining of the clarification tag
            nc_count = len(re.findall(r'\[NEEDS CLARIFICATION', content))
            word_count = len(content.split())
            us_id = file.split('_')[0] if '_' in file else file.replace('.md', '')

            raw_data.append({
                'Experimental Block': subfolder,
                'User Story': us_id,
                'NC_Count': nc_count,
                'Word_Count': word_count
            })

    if raw_data:
        df_detailed = pd.DataFrame(raw_data)

        # Statistical aggregation for the summary sheet
        df_aggregated = df_detailed.groupby('Experimental Block').agg(
            Total_US=('User Story', 'count'),
            Total_NC=('NC_Count', 'sum'),
            Mean_NC=('NC_Count', 'mean'),
            Mean_Words=('Word_Count', 'mean')
        ).reset_index()

        # Saving the two structured sheets inside the same Excel file
        excel_path = 'artifact1_clarification_density.xlsx'
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            df_aggregated.to_excel(writer, sheet_name='Experiment Summary', index=False)
            df_detailed.to_excel(writer, sheet_name='Granular Data', index=False)

        print(f"✨ Success! Scientific spreadsheet generated at: '{excel_path}'")
    else:
        print("⚠️ No data was found in the subfolders of 'clarifications/'.")

if __name__ == '__main__':
    extract_metrics_to_excel()
