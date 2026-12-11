import subprocess

cmds = [
    ['git', 'ls-files', '--', 'docs/qa/m5-13/', 'docs/M5_13_CURRENT_STATE.md', 'docs/M5_13_CONTACT_SIGNAL_VALIDATION.md', 'tools/m513_*.py'],
    ['git', 'ls-files', '--', 'docs/qa/m5-14/', 'docs/M5_14_CURRENT_STATE.md', 'docs/M5_14_CONTACT_SIGNAL_VALIDATION.md', 'tools/m514_*.py'],
    ['git', 'ls-files', '--', 'docs/qa/action-review-hotfix-01/', 'docs/PROJECT_STATUS.md', 'docs/qa/m5-14/contact-validator-correction.json', 'tools/m514_validate_contact.py'],
    ['git', 'log', '--oneline', '-5'],
    ['git', 'rev-parse', 'HEAD'],
]

with open('phase_b_results2.txt', 'w', encoding='utf-8') as f:
    for cmd in cmds:
        r = subprocess.run(cmd, capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
        f.write(f'===== CMD: {" ".join(cmd)} =====\n')
        f.write(f'RETURNCODE: {r.returncode}\n')
        f.write('--- STDOUT ---\n' + r.stdout)
        f.write('--- STDERR ---\n' + r.stderr)
        f.write('\n\n')

print('Phase B2 complete. Saved to phase_b_results2.txt')
