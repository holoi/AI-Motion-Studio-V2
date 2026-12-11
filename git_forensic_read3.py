files = [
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

with open('D:\\AI-Motion-Studio-V2\\git_forensic_b_combined.txt', 'w', encoding='utf-8') as f:
    f.write(combined)

print(combined)
