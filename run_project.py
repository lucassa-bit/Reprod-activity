import os
import subprocess

def run_experiment_block(current_subfolder):
    input_folder = os.path.join("inputs", current_subfolder)
    output_folder = os.path.join("clarifications", current_subfolder)

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"📁 Output folder created: {output_folder}")

    if not os.path.exists(input_folder):
        print(f"❌ Error: The input folder '{input_folder}' does not exist. Generate the inputs first.")
        return

    md_files = sorted([f for f in os.listdir(input_folder) if f.endswith(".md")])

    if not md_files:
        print(f"⚠️ No .md file found in: {input_folder}")
        return

    print(f"🚀 Starting the round for the block: {current_subfolder} ({len(md_files)} stories)")
    print("-" * 60)

    for file in md_files:
        input_path = os.path.join(input_folder, file)
        base_name = os.path.splitext(file)[0]
        output_path = os.path.join(output_folder, f"{base_name}_clarified.md")

        print(f"🔄 Processing: {file} ...")

        claude_command = f'claude "/speckit.clarify {input_path}"'

        try:
            result = subprocess.run(
                claude_command,
                shell=True,
                capture_output=True,
                text=True,
                encoding="utf-8"
            )

            with open(output_path, "w", encoding="utf-8") as f_out:
                if result.stdout:
                    f_out.write(result.stdout)
                else:
                    f_out.write(f"# Error or Empty Output\n\n{result.stderr}")

            print(f"✅ Report saved: {output_path}")

        except Exception as e:
            print(f"❌ Critical error while processing {file}: {e}")

    print("-" * 60)
    print(f"✨ Round of block '{current_subfolder}' completed successfully!")

# ==========================================
# EXECUTION OF THE CURRENT ROUND
# ==========================================

# CURRENT_BLOCK = "1_baseline"
# CURRENT_BLOCK = "2_sintatics"
# CURRENT_BLOCK = "3_semantics"
CURRENT_BLOCK = "4_pragmatics"

run_experiment_block(CURRENT_BLOCK)
