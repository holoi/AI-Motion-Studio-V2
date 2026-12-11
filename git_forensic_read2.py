files = [
    'git_forensic_phase_a.txt',
    'git_forensic_phase_a2.txt',
    'git_forensic_phase_a3.txt',
    'phase_b_results.txt',
    'phase_b_results2.txt',
]

combined = ''
for fname in files:
    try:
        with open('D:\\AI-Motion-Studio-V2\\' + fname, 'r', encoding='utf-8', errors='replace') as f:
            combined += f'===== {fname} =====\n'
            combined += f.read()
            combined += '\n'
    except Exception:
        combined += f'===== {fname} ===== NOT FOUND\n'

with open('D:\\AI-Motion-Studio-V2\\git_forensic_combined.txt', 'w', encoding='utf-8') as f:
    f.write(combined)

# Print only the git log sections and ls-files sections for now
import re
# Just print the full content, it's manageable
print(combined)
