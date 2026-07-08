import os
import re
import pandas as pd
from openpyxl import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from sklearn.metrics import cohen_kappa_score

def calculate_inspection_metrics():
    # Path configuration matching your repository layout
    base_dir = os.path.join('evaluation', 'audit-specialists')
    file_j1 = os.path.join(base_dir, 'audit1.xlsx') # Specialist 1's workbook
    file_j2 = os.path.join(base_dir, 'audit2.xlsx') # Specialist 2's workbook (with notes)
    file_answer_key = 'answer_key_decryption.xlsx'

    if not all(os.path.exists(f) for f in [file_j1, file_j2, file_answer_key]):
        print("❌ Error: Specialist workbooks or decryption key not found.")
        print(f"Please verify paths:\n- {file_j1}\n- {file_j2}\n- {file_answer_key}")
        return

    print("📊 Loading inspection data (Normalizing headers by structural position)...")

    # Read the first available sheet from each file
    df_j1_raw = pd.read_excel(file_j1, sheet_name=0)
    df_j2_raw = pd.read_excel(file_j2, sheet_name=0)
    df_key = pd.read_excel(file_answer_key)

    def normalize_judge_dataframe(df):
        while df.iloc[0].isnull().sum() > len(df.columns) / 2:
            df = df.iloc[1:].reset_index(drop=True)
            if df.empty: break

        standard_columns = [
            'Instance ID', 'User Story ID', 'User Story Text', 'IA Clarification Question',
            'Expert Evaluation (Dropdown 1)', 'Protocol Anchor Criteria (Dropdown 2)',
            'Theoretical Justification Notes'
        ]

        num_columns = min(len(df.columns), len(standard_columns))
        mapping = {df.columns[i]: standard_columns[i] for i in range(num_columns)}
        df = df.rename(columns=mapping)
        return df

    # Normalize dataframes structurally
    df_j1 = normalize_judge_dataframe(df_j1_raw)
    df_j2 = normalize_judge_dataframe(df_j2_raw)
    df_key.columns = df_key.columns.str.strip()

    # Sort structurally to align rows perfectly
    df_j1 = df_j1.sort_values('Instance ID').reset_index(drop=True)
    df_j2 = df_j2.sort_values('Instance ID').reset_index(drop=True)
    df_key = df_key.sort_values('Instance ID').reset_index(drop=True)

    # FIX: Treating strings while keeping Pandas native NaNs before the calculation
    macro_votes_j1 = df_j1['Expert Evaluation (Dropdown 1)'].copy().astype(str).str.strip()
    macro_votes_j2 = df_j2['Expert Evaluation (Dropdown 1)'].copy().astype(str).str.strip()
    anchor_votes_j1 = df_j1['Protocol Anchor Criteria (Dropdown 2)'].copy().astype(str).str.strip()
    anchor_votes_j2 = df_j2['Protocol Anchor Criteria (Dropdown 2)'].copy().astype(str).str.strip()

    kappa_macro = cohen_kappa_score(macro_votes_j1, macro_votes_j2)
    kappa_anchor = cohen_kappa_score(anchor_votes_j1, anchor_votes_j2)

    def interpret_kappa(k):
        if k < 0: return "Poor agreement"
        elif k <= 0.20: return "Slight agreement"
        elif k <= 0.40: return "Fair agreement"
        elif k <= 0.60: return "Moderate agreement"
        elif k <= 0.80: return "Substantial agreement"
        else: return "Almost perfect agreement"

    print("\n" + "═"*60)
    print("📈 STATISTICAL INTER-RATER RELIABILITY (COHEN'S KAPPA)")
    print("═"*60)
    print(f"• Macro Kappa (Dropdown 1): {kappa_macro:.4f} ({interpret_kappa(kappa_macro)})")
    print(f"• Anchor Kappa (Dropdown 2): {kappa_anchor:.4f} ({interpret_kappa(kappa_anchor)})")
    print("═"*60)

    divergences = []
    consensus_instances = []

    for i in range(len(df_j1)):
        inst_id = df_j1.loc[i, 'Instance ID']
        us_id = df_j1.loc[i, 'User Story ID']
        us_text = df_j1.loc[i, 'User Story Text']
        question = df_j1.loc[i, 'IA Clarification Question']

        v_m1, v_m2 = macro_votes_j1[i], macro_votes_j2[i]
        v_a1, v_a2 = anchor_votes_j1[i], anchor_votes_j2[i]

        just_j2 = df_j2.loc[i, 'Theoretical Justification Notes']
        real_block = df_key.loc[i, 'Real Block (Hidden)'] if i < len(df_key) else "Unknown"

        def clean_str(val):
            return "" if pd.isna(val) or str(val).lower() in ['nan', 'none', ''] else str(val).strip()

        if clean_str(v_m1) == clean_str(v_m2) and clean_str(v_a1) == clean_str(v_a2):
            consensus_instances.append({
                'Instance ID': inst_id,
                'User Story ID': us_id,
                'User Story Text': us_text,
                'IA Clarification Question': question,
                'Expert Evaluation (Dropdown 1)': v_m2,
                'Protocol Anchor Criteria (Dropdown 2)': v_a2,
                'Theoretical Justification Notes': just_j2 if pd.notna(just_j2) else ""
            })
        else:
            conflict_type = "Macro Divergence" if clean_str(v_m1) != clean_str(v_m2) else "Anchor Divergence"
            divergences.append({
                'Conflict Type': conflict_type,
                'Instance ID': inst_id,
                'User Story ID': us_id,
                'User Story Text': us_text,
                'IA Clarification Question': question,
                'Specialist 1 (Macro)': v_m1,
                'Specialist 1 (Anchor)': v_a1,
                'Specialist 2 (Macro)': v_m2,
                'Specialist 2 (Anchor)': v_a2,
                'Specialist 2 Notes': just_j2 if pd.notna(just_j2) else "",
                'Experimental Treatment (Hidden)': real_block
            })

    # Styling Assets
    font_text = Font(name="Segoe UI", size=10)
    font_header = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    font_bold = Font(name="Segoe UI", size=10, bold=True)
    thin_border = Border(left=Side(style='thin', color='BDC3C7'), right=Side(style='thin', color='BDC3C7'),
                         top=Side(style='thin', color='BDC3C7'), bottom=Side(style='thin', color='BDC3C7'))

    # Generating Consensus Spreadsheet
    if consensus_instances:
        consolidated_path = os.path.join('evaluation', 'consolidated_consensus_audit.xlsx')
        wb_cons = Workbook()
        ws_cons = wb_cons.active
        ws_cons.title = "Consensus Dataset"
        ws_cons.views.sheetView[0].showGridLines = True

        header_fill_cons = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
        headers_cons = [
            "Instance ID", "User Story ID", "User Story Text", "IA Clarification Question",
            "Expert Evaluation (Dropdown 1)", "Protocol Anchor Criteria (Dropdown 2)",
            "Theoretical Justification Notes"
        ]

        for col_idx, text in enumerate(headers_cons, 1):
            cell = ws_cons.cell(row=1, column=col_idx, value=text)
            cell.font = font_header
            cell.fill = header_fill_cons
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        for idx, item in enumerate(consensus_instances):
            r_idx = idx + 2
            ws_cons.cell(row=r_idx, column=1, value=item['Instance ID']).font = font_bold
            ws_cons.cell(row=r_idx, column=2, value=item['User Story ID']).font = font_bold
            ws_cons.cell(row=r_idx, column=3, value=item['User Story Text']).font = font_text
            ws_cons.cell(row=r_idx, column=4, value=item['IA Clarification Question']).font = font_text
            ws_cons.cell(row=r_idx, column=5, value=item['Expert Evaluation (Dropdown 1)']).font = font_text
            ws_cons.cell(row=r_idx, column=6, value=item['Protocol Anchor Criteria (Dropdown 2)']).font = font_text
            ws_cons.cell(row=r_idx, column=7, value=item['Theoretical Justification Notes']).font = font_text

            for c in range(1, 8):
                cell = ws_cons.cell(row=r_idx, column=c)
                cell.border = thin_border
                if c in [1, 2, 5, 6]:
                    cell.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

        ws_cons.column_dimensions['A'].width = 14
        ws_cons.column_dimensions['B'].width = 15
        ws_cons.column_dimensions['C'].width = 40
        ws_cons.column_dimensions['D'].width = 55
        ws_cons.column_dimensions['E'].width = 30
        ws_cons.column_dimensions['F'].width = 32
        ws_cons.column_dimensions['G'].width = 32
        ws_cons.row_dimensions[1].height = 28

        wb_cons.save(consolidated_path)
        print(f"✅ Success! Matching records styled and exported to: '{consolidated_path}'")

    if divergences:
        df_div = pd.DataFrame(divergences)
        output_path = os.path.join('evaluation', 'senior_adjudication_workbook.xlsx')

        wb = Workbook()
        ws = wb.active
        ws.title = "Conflicts to Resolve"
        ws.views.sheetView[0].showGridLines = True

        header_fill_div = PatternFill(start_color="A04000", end_color="A04000", fill_type="solid")
        headers_div = list(df_div.columns) + [
            "Adjudicator Final Vote (Dropdown 1)",
            "Adjudicator Final Anchor (Dropdown 2)",
            "Adjudicator Rational Justification"
        ]

        for col_idx, h_text in enumerate(headers_div, 1):
            cell = ws.cell(row=1, column=col_idx, value=h_text)
            cell.font = font_header
            cell.fill = header_fill_div
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        dv_macro_adj = DataValidation(type="list", formula1='"Classical Normative Scope,Extended Scope (New AI Dimension)"', allow_blank=True)
        dv_anchor_adj = DataValidation(
            type="list",
            formula1='"Missing Structure,Multiple Interpretations,Missing Essential Info,No Acceptance Test,Internal Contradiction,Intelligible but AI requires more,Limits & Formats,Exception Handling,Consistency Rules"',
            allow_blank=True
        )
        ws.add_data_validation(dv_macro_adj)
        ws.add_data_validation(dv_anchor_adj)

        for idx, row in df_div.iterrows():
            r_idx = idx + 2
            for c_idx, col_name in enumerate(df_div.columns, 1):
                val = row[col_name]
                cell = ws.cell(row=r_idx, column=c_idx, value=val)
                cell.font = font_bold if c_idx in [2, 3] else font_text
                cell.border = thin_border

                if c_idx in [4, 5, 10]:
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                else:
                    cell.alignment = Alignment(horizontal="center", vertical="top")

            cell_macro_vote = ws.cell(row=r_idx, column=len(headers_div)-2, value="")
            cell_anchor_vote = ws.cell(row=r_idx, column=len(headers_div)-1, value="")
            cell_final_just = ws.cell(row=r_idx, column=len(headers_div), value="")

            cell_macro_vote.border = thin_border
            cell_anchor_vote.border = thin_border
            cell_final_just.border = thin_border

            dv_macro_adj.add(cell_macro_vote)
            dv_anchor_adj.add(cell_anchor_vote)

        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(min(max_len + 3, 45), 12)

        ws.column_dimensions['D'].width = 35
        ws.column_dimensions['E'].width = 50
        ws.column_dimensions['L'].width = 30
        ws.column_dimensions['M'].width = 32
        ws.column_dimensions['N'].width = 35
        ws.row_dimensions[1].height = 28

        wb.save(output_path)
        print(f"⚖️ Success! Conflict adjudication workbook generated at: '{output_path}'")
        print(f"Total variance instances requiring third-party tie-breaking: {len(df_div)}")
    else:
        print("🎉 Remarkable! 100% absolute consensus reached between peer specialists.")

if __name__ == '__main__':
    calculate_inspection_metrics()
