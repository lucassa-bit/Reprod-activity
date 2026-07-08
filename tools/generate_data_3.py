import os
import re
import pandas as pd
from openpyxl import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def generate_judges_field_ordered_by_block():
    consolidated_path = 'operational_experiment_consolidated.xlsx'

    if not os.path.exists(consolidated_path):
        print(f"❌ Error: The file '{consolidated_path}' was not found.")
        return

    df_source = pd.read_excel(consolidated_path)
    instance_pool = []

    print("🔍 Processing and splitting questions into atomic instances...")
    for _, row in df_source.iterrows():
        if row['Presence/Absence'] == 'Execution Error':
            continue

        us_text = row['Input']
        real_block = row['Experimental Condition']
        output_source = row['Folder/Output']
        block_questions = str(row['Full Question Text'])

        # Extracts the numeric US ID from inside the file path (e.g., US_001)
        us_match = re.search(r'US_(\d+)', output_source)
        us_num_str = us_match.group(1) if us_match else "000"
        us_id_num = int(us_num_str) if us_match else 999

        # 🔥 FORMATTING THE IDS ACCORDING TO THE REQUIRED CRITERIA:
        # US-00X (clean/baseline), US-00Xst (sintatics), US-00Xsm (semantics), US-00Xpg (pragmatics)
        if '1_baseline' in output_source:
            formatted_us_id = f"US-{us_num_str}"
        elif '2_sintatics' in output_source:
            formatted_us_id = f"US-{us_num_str}st"
        elif '3_semantics' in output_source:
            formatted_us_id = f"US-{us_num_str}sm"
        elif '4_pragmatics' in output_source:
            formatted_us_id = f"US-{us_num_str}pg"
        else:
            formatted_us_id = f"US-{us_num_str}"

        question_list = [p.replace('• ', '').strip() for p in block_questions.split('\n\n') if p.strip()]

        for idx, ai_question in enumerate(question_list, 1):
            if any(term in ai_question for term in ["No interruption", "None.", "EMPTY OUTPUT"]):
                continue

            instance_pool.append({
                'Real Block (Hidden)': real_block,
                'US_Num_Order': us_id_num,
                'Question_Num_Order': idx,
                'Output Source (Hidden)': output_source,
                'User Story ID': formatted_us_id,
                'User Story Text': us_text,
                'IA Clarification Question': ai_question
            })

    if not instance_pool:
        print("⚠️ No substantive question was found for auditing.")
        return

    # --- 🔥 STRICT ORDERING BY EXPERIMENTAL BLOCK ---
    block_weights = {
        'Baseline (Control Group - PO)': 1,
        'Syntactic Mutant (Grammar/Form Failure)': 2,
        'Semantic Mutant (Internal Logic Failure)': 3,
        'Pragmatic Mutant (Scope/Portfolio Failure)': 4,
        'Combined Mutant (Multiple Defects - P8)': 5
    }

    # Sorts sequentially by Block weight, US numeric ID and question order
    instance_pool.sort(key=lambda x: (
        block_weights.get(x['Real Block (Hidden)'], 99),
        x['US_Num_Order'],
        x['Question_Num_Order']
    ))

    # Initialize Workbook
    wb = Workbook()

    # --- SHEET 1: THE OPERATIONAL PROTOCOL GUIDE (ENGLISH) ---
    ws_guide = wb.active
    ws_guide.title = "Protocol Guidelines"
    ws_guide.views.sheetView[0].showGridLines = True

    fill_navy = PatternFill(start_color="1B4F72", end_color="1B4F72", fill_type="solid")
    fill_gray_light = PatternFill(start_color="F2F4F4", end_color="F2F4F4", fill_type="solid")
    font_title = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    font_text = Font(name="Segoe UI", size=10)
    thin_border = Border(left=Side(style='thin', color='BDC3C7'), right=Side(style='thin', color='BDC3C7'),
                         top=Side(style='thin', color='BDC3C7'), bottom=Side(style='thin', color='BDC3C7'))

    headers_guide = ["Macro Classification", "Decision Anchor Criteria / Guideline Metric"]
    for col, text in enumerate(headers_guide, 1):
        cell = ws_guide.cell(row=1, column=col, value=text)
        cell.font = font_title
        cell.fill = fill_navy
        cell.alignment = Alignment(horizontal="center", vertical="center")

    protocol_rules = [
        ("Classical Normative Scope", "Missing Actor, Action, Outcome, or core business value structural components"),
        ("Classical Normative Scope", "Ambiguous requirement text allowing multiple conflicting logical interpretations"),
        ("Classical Normative Scope", "Lack of essential domain info preventing understanding of system behavior"),
        ("Classical Normative Scope", "Impossibility of deriving a basic functional acceptance test from the statement"),
        ("Classical Normative Scope", "Explicit internal contradiction or logical clash within the story sentence"),
        ("Extended Scope (New AI Dimension)", "Story is perfectly intelligible to humans, but the LLM demands low-level parameters"),
        ("Extended Scope (New AI Dimension)", "Question targets data types, strict validation formats, or variable numerical bounds"),
        ("Extended Scope (New AI Dimension)", "Demands exception handling rules, system failure states, or empty-state paths"),
        ("Extended Scope (New AI Dimension)", "Requests peripheral consistency rules or downstream transactional ecosystem integrity constraints")
    ]

    for idx, (macro, desc) in enumerate(protocol_rules, 2):
        c1 = ws_guide.cell(row=idx, column=1, value=macro)
        c2 = ws_guide.cell(row=idx, column=2, value=desc)
        c1.font = Font(name="Segoe UI", size=10, bold=True)
        c2.font = font_text
        c1.border = thin_border
        c2.border = thin_border
        if idx % 2 == 0:
            c1.fill = fill_gray_light
            c2.fill = fill_gray_light

    ws_guide.column_dimensions['A'].width = 38
    ws_guide.column_dimensions['B'].width = 75

    # --- SHEET 2: EVALUATION WORKBOOK (ENGLISH HEADERS & SUFFIXED IDS) ---
    ws_eval = wb.create_sheet(title="Evaluation Workbook")
    ws_eval.views.sheetView[0].showGridLines = True

    header_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
    font_header = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")

    # Column names set internationally to English
    headers_eval = [
        "Instance ID",
        "User Story ID",
        "User Story Text",
        "IA Clarification Question",
        "Expert Evaluation (Dropdown 1)",
        "Protocol Anchor Criteria (Dropdown 2)",
        "Theoretical Justification Notes"
    ]

    for col_idx, text in enumerate(headers_eval, 1):
        cell = ws_eval.cell(row=1, column=col_idx, value=text)
        cell.font = font_header
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Injects the English Dropdowns matching the new columns
    dv_macro = DataValidation(type="list", formula1='"Classical Normative Scope,Extended Scope (New AI Dimension)"', allow_blank=True)
    ws_eval.add_data_validation(dv_macro)

    dv_anchor = DataValidation(
        type="list",
        formula1='"Missing Structure,Multiple Interpretations,Missing Essential Info,No Acceptance Test,Internal Contradiction,Intelligible but AI requires more,Limits & Formats,Exception Handling,Consistency Rules"',
        allow_blank=True
    )
    ws_eval.add_data_validation(dv_anchor)

    print("✏️ Injecting instances with custom IDs and block ordering...")
    for idx, item in enumerate(instance_pool, 1):
        seq_id = f"INST_{idx:03d}"
        r_idx = idx + 1

        ws_eval.cell(row=r_idx, column=1, value=seq_id).font = Font(name="Segoe UI", size=10, bold=True)
        ws_eval.cell(row=r_idx, column=2, value=item['User Story ID']).font = Font(name="Segoe UI", size=10, bold=True)
        ws_eval.cell(row=r_idx, column=3, value=item['User Story Text']).font = font_text
        ws_eval.cell(row=r_idx, column=4, value=item['IA Clarification Question']).font = font_text
        ws_eval.cell(row=r_idx, column=5, value="").font = font_text
        ws_eval.cell(row=r_idx, column=6, value="").font = font_text
        ws_eval.cell(row=r_idx, column=7, value="").font = font_text

        dv_macro.add(ws_eval.cell(row=r_idx, column=5))
        dv_anchor.add(ws_eval.cell(row=r_idx, column=6))

        for c in range(1, 8):
            cell = ws_eval.cell(row=r_idx, column=c)
            cell.border = thin_border
            if c in [1, 2, 5, 6]:
                cell.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
            else:
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

    # Width adjustment to accommodate the new ID column
    ws_eval.column_dimensions['A'].width = 14
    ws_eval.column_dimensions['B'].width = 15
    ws_eval.column_dimensions['C'].width = 40
    ws_eval.column_dimensions['D'].width = 55
    ws_eval.column_dimensions['E'].width = 30
    ws_eval.column_dimensions['F'].width = 32
    ws_eval.column_dimensions['G'].width = 32
    ws_eval.row_dimensions[1].height = 28

    # Saves the final files updated in English
    judges_file = 'judges_blocks_audit_template.xlsx'
    wb.save(judges_file)

    for idx, item in enumerate(instance_pool, 1):
        item['Instance ID'] = f"INST_{idx:03d}"

    df_answer_key = pd.DataFrame(instance_pool)
    df_answer_key = df_answer_key[['Instance ID', 'User Story ID', 'Real Block (Hidden)', 'US_Num_Order', 'Output Source (Hidden)', 'User Story Text', 'IA Clarification Question']]
    df_answer_key.to_excel('answer_key_decryption.xlsx', index=False)

    print("\n" + "═"*70)
    print("📈 EVALUATION WORKBOOK IN ENGLISH RESTRUCTURED BY BLOCKS SUCCESSFULLY!")
    print("═"*70)
    print(f"📁 Ordered Evaluation File: '{judges_file}'")
    print(f"🔑 Internal Decryption Key Synchronized: 'answer_key_decryption.xlsx'")
    print("═"*70)

if __name__ == '__main__':
    generate_judges_field_ordered_by_block()
