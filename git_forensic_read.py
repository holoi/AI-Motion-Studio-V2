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
    except Exception as e:
        combined += f'===== {fname} ===== NOT FOUND: {e}\n'

with open('D:\\AI-Motion-Studio-V2\\git_forensic_combined.txt', 'w', encoding='utf-8') as f:
    f.write(combined)

print('Combined file saved to git_forensic_combined.txt')
