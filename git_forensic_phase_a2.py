import subprocess

cmds = {
    'diff_cached_stat': ['git', 'diff', '--cached', '--stat'],
    'diff_name_status': ['git', 'diff', '--name-status'],
    'log_m5_12_docs': ['git', 'log', '--all', '--oneline', '--', 'docs/qa/m5-12/'],
    'log_m5_12_md': ['git', 'log', '--all', '--oneline', '--', 'docs/M5_12_CURRENT_STATE.md', 'docs/M5_12_MOTION_PROBE_VALIDATION.md'],
    'log_m5_12_tools': ['git', 'log', '--all', '--oneline', '--', 'tools/m512_*.py'],
    'ls_files_m5_12': ['git', 'ls-files', '--', 'docs/qa/m5-12/', 'docs/M5_12_CURRENT_STATE.md', 'docs/M5_12_MOTION_PROBE_VALIDATION.md', 'tools/m512_*.py'],
    'ls_files_m5_13': ['git', 'ls-files', '--', 'docs/qa/m5-13/', 'docs/M5_13_CURRENT_STATE.md', 'docs/M5_13_CONTACT_SIGNAL_VALIDATION.md', 'tools/m513_*.py'],
    'ls_files_m5_14': ['git', 'ls-files', '--', 'docs/qa/m5-14/', 'docs/M5_14_CURRENT_STATE.md', 'docs/M5_14_CONTACT_SIGNAL_VALIDATION.md', 'tools/m514_*.py'],
    'ls_files_hotfix': ['git', 'ls-files', '--', 'docs/qa/action-review-hotfix-01/', 'docs/PROJECT_STATUS.md', 'docs/qa/m5-14/contact-validator-correction.json', 'tools/m514_validate_contact.py'],
}

results = {}
for key, cmd in cmds.items():
    r = subprocess.run(cmd, capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
    results[key] = {
        'returncode': r.returncode,
        'stdout': r.stdout,
        'stderr': r.stderr,
    }

with open('git_forensic_phase_a2.txt', 'w', encoding='utf-8') as f:
    for k, v in results.items():
        f.write(f'===== CMD: {k} =====\n')
        f.write(f'RETURNCODE: {v["returncode"]}\n')
        f.write('--- STDOUT ---\n')
        f.write(v['stdout'])
        f.write('\n--- STDERR ---\n')
        f.write(v['stderr'])
        f.write('\n\n')

print('Phase A2 complete. Saved to git_forensic_phase_a2.txt')
for k, v in results.items():
    print(f'  {k}: rc={v["returncode"]}')
