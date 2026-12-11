import subprocess

cmds = [
    ['git', 'diff', '--cached', '--stat'],
    ['git', 'diff', '--name-status'],
    ['git', 'log', '--all', '--oneline', '--', 'docs/qa/m5-12/'],
    ['git', 'log', '--all', '--oneline', '--', 'docs/M5_12_CURRENT_STATE.md', 'docs/M5_12_MOTION_PROBE_VALIDATION.md'],
    ['git', 'log', '--all', '--oneline', '--', 'tools/m512_*.py'],
    ['git', 'ls-files', '--', 'docs/qa/m5-12/', 'docs/M5_12_CURRENT_STATE.md', 'docs/M5_12_MOTION_PROBE_VALIDATION.md', 'tools/m512_*.py'],
    ['git', 'ls-files', '--', 'docs/qa/m5-13/', 'docs/M5_13_CURRENT_STATE.md', 'docs/M5_13_CONTACT_SIGNAL_VALIDATION.md', 'tools/m513_*.py'],
    ['git', 'ls-files', '--', 'docs/qa/m5-14/', 'docs/M5_14_CURRENT_STATE.md', 'docs/M5_14_CONTACT_SIGNAL_VALIDATION.md', 'tools/m514_*.py'],
    ['git', 'ls-files', '--', 'docs/qa/action-review-hotfix-01/', 'docs/PROJECT_STATUS.md', 'docs/qa/m5-14/contact-validator-correction.json', 'tools/m514_validate_contact.py'],
]

with open('git_forensic_phase_a3.txt', 'w', encoding='utf-8') as f:
    for cmd in cmds:
        r = subprocess.run(cmd, capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
        f.write(f'===== CMD: {" ".join(cmd)} =====\n')
        f.write(f'RETURNCODE: {r.returncode}\n')
        f.write('--- STDOUT ---\n')
        f.write(r.stdout)
        f.write('\n--- STDERR ---\n')
        f.write(r.stderr)
        f.write('\n\n')

print('Phase A3 complete. Saved to git_forensic_phase_a3.txt')
