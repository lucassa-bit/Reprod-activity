import os
import sys
import pandas as pd
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def find_file_in_repository(target_name):
    """Scans the current directory to find the file even if there is folder variation."""
    for root, _, files in os.walk('.'):
        for file in files:
            if file.lower() == target_name.lower():
                return os.path.join(root, file)
    return None

def consolidate_final_experiment_dataset():
    print("🔍 Scanning repository folders for your experimental logs...")

    # Dynamic search to avoid broken paths
    file_j1 = find_file_in_repository('audit1.xlsx')
    file_j2 = find_file_in_repository('audit2.xlsx')
    file_adjudication = find_file_in_repository('senior_adjudication_workbook.xlsx')

    # Validation and friendly on-screen report
    errors = False
    if not file_j1:
        print("❌ Error: 'audit1.xlsx' (Specialist 1's file) could not be located in your folders.")
        errors = True
    else:
        print(f"-> Found audit1 at: {file_j1}")

    if not file_j2:
        print("❌ Error: 'audit2.xlsx' (Specialist 2's file) could not be located in your folders.")
        errors = True
    else:
        print(f"-> Found audit2 at: {file_j2}")

    if not file_adjudication:
        print("❌ Error: 'senior_adjudication_workbook.xlsx' could not be located in your folders.")
        errors = True
    else:
        print(f"-> Found adjudicator file at: {file_adjudication}")

    if errors:
        print("\n💡 Tip: Please check your filenames or verify you are running the script from the 'experimento-icse' root folder.")
        return

    print("\n📊 Extracting base data and processing consensus instances...")
    df_j1_raw = pd.read_excel(file_j1, sheet_name=0)
    df_j2_raw = pd.read_excel(file_j2, sheet_name=0)
    df_adj = pd.read_excel(file_adjudication)

    def normalize_judge_dataframe(df):
        while df.iloc[0].isnull().sum() > len(df.columns) / 2:
            df = df.iloc[1:].reset_index(drop=True)
            if df.empty: break
        standard_columns = [
            'Instance ID', 'User Story ID', 'User Story Text', 'IA Clarification Question',
            'Expert Evaluation (Dropdown 1)', 'Protocol Anchor Criteria (Dropdown 2)',
            'Theoretical Justification Notes'
        ]
        mapping = {df.columns[i]: standard_columns[i] for i in range(min(len(df.columns), len(standard_columns)))}
        return df.rename(columns=mapping).sort_values('Instance ID').reset_index(drop=True)

    df_j1 = normalize_judge_dataframe(df_j1_raw)
    df_j2 = normalize_judge_dataframe(df_j2_raw)
    df_adj.columns = df_adj.columns.str.strip()

    final_records = []
    conflict_ids = set(df_adj['Instance ID'].astype(str).str.strip().tolist())

    # 1. Groups Mutual Consensus instances
    for i in range(len(df_j1)):
        inst_id = str(df_j1.loc[i, 'Instance ID']).strip()

        if inst_id in conflict_ids:
            continue

        final_records.append({
            'Instance ID': df_j1.loc[i, 'Instance ID'],
            'User Story ID': df_j1.loc[i, 'User Story ID'],
            'User Story Text': df_j1.loc[i, 'User Story Text'],
            'IA Clarification Question': df_j1.loc[i, 'IA Clarification Question'],
            'Final Expert Evaluation': df_j2.loc[i, 'Expert Evaluation (Dropdown 1)'],
            'Final Protocol Anchor': df_j2.loc[i, 'Protocol Anchor Criteria (Dropdown 2)'],
            'Resolution Type': 'Peer Consensus',
            'Theoretical Notes': df_j2.loc[i, 'Theoretical Justification Notes'] if pd.notna(df_j2.loc[i, 'Theoretical Justification Notes']) else ""
        })

    # 2. Injects decisions resolved by Adjudication
    print("⚖️ Integrating adjusted senior adjudication records...")
    col_macro_final = 'Adjudicator Final Vote (Dropdown 1)'
    col_anchor_final = 'Adjudicator Final Anchor (Dropdown 2)'
    col_notes_final = 'Adjudicator Rational Justification'

    cnt_adj = 0
    for _, row in df_adj.iterrows():
        final_records.append({
            'Instance ID': row['Instance ID'],
            'User Story ID': row['User Story ID'],
            'User Story Text': row['User Story Text'],
            'IA Clarification Question': row['IA Clarification Question'],
            'Final Expert Evaluation': row[col_macro_final],
            'Final Protocol Anchor': row[col_anchor_final],
            'Resolution Type': 'Senior Adjudication',
            'Theoretical Notes': row[col_notes_final] if pd.notna(row[col_notes_final]) else ""
        })
        cnt_adj += 1

    df_final = pd.DataFrame(final_records)
    df_final = df_final.sort_values('Instance ID').reset_index(drop=True)

    # ─── 💾 GENERATING THE GROUND TRUTH TEMPLATE VIA OPENPYXL ───
    # Saves to the default evaluation folder if it exists, otherwise to the current root
    output_dir = 'evaluation' if os.path.exists('evaluation') else '.'
    final_path = os.path.join(output_dir, 'final_qualitative_dataset_icse.xlsx')

    wb = Workbook()
    ws = wb.active
    ws.title = "Ground Truth Dataset"
    ws.views.sheetView[0].showGridLines = True

    header_fill = PatternFill(start_color="1E8449", end_color="1E8449", fill_type="solid") # Green Theme
    font_header = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    font_text = Font(name="Segoe UI", size=10)
    font_bold = Font(name="Segoe UI", size=10, bold=True)
    thin_border = Border(left=Side(style='thin', color='BDC3C7'), right=Side(style='thin', color='BDC3C7'),
                         top=Side(style='thin', color='BDC3C7'), bottom=Side(style='thin', color='BDC3C7'))

    headers = list(df_final.columns)
    for col_idx, h_text in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=h_text)
        cell.font = font_header
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for idx, row in df_final.iterrows():
        r_idx = idx + 2
        for c_idx, col_name in enumerate(df_final.columns, 1):
            val = row[col_name]
            cell = ws.cell(row=r_idx, column=c_idx, value=val)

            if c_idx in [1, 2, 7]:
                cell.font = font_bold
                cell.alignment = Alignment(horizontal="center", vertical="top")
            elif c_idx in [5, 6]:
                cell.font = font_text
                cell.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
            else:
                cell.font = font_text
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            cell.border = thin_border

    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(min(max_len + 3, 45), 12)

    ws.column_dimensions['C'].width = 38
    ws.column_dimensions['D'].width = 50
    ws.column_dimensions['E'].width = 30
    ws.column_dimensions['F'].width = 32
    ws.column_dimensions['H'].width = 35
    ws.row_dimensions[1].height = 28

    wb.save(final_path)
    print("\n" + "═"*70)
    print("🏆 FINAL GROUND TRUTH DATASET GENERATED SUCCESSFULLY!")
    print("═"*70)
    print(f"📁 Target Output File: '{final_path}'")
    print(f"📊 Integrated Conflicts: {cnt_adj}")
    print(f"📊 Total Dataset Rows: {len(df_final)}")
    print("═"*70)

if __name__ == '__main__':
    consolidate_final_experiment_dataset()
