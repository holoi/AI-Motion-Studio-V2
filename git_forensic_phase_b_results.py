import subprocess

results = []
results.append('===== PHASE A3: GIT FORENSIC DETAILS =====')
results.append('')

# diff --cached --stat
r1 = subprocess.run(['git', 'diff', '--cached', '--stat'], capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
results.append('===== CMD: git diff --cached --stat =====')
results.append(f'RETURNCODE: {r1.returncode}')
results.append('--- STDOUT ---\n' + r1.stdout)
results.append('--- STDERR ---\n' + r1.stderr)
results.append('')

# diff --name-status
r2 = subprocess.run(['git', 'diff', '--name-status'], capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
results.append('===== CMD: git diff --name-status =====')
results.append(f'RETURNCODE: {r2.returncode}')
results.append('--- STDOUT ---\n' + r2.stdout)
results.append('--- STDERR ---\n' + r2.stderr)
results.append('')

# git log for M5.12 paths
r3 = subprocess.run(['git', 'log', '--all', '--oneline', '--', 'docs/qa/m5-12/'], capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
results.append('===== CMD: git log --all --oneline -- docs/qa/m5-12/ =====')
results.append(f'RETURNCODE: {r3.returncode}')
results.append('--- STDOUT ---\n' + r3.stdout)
results.append('--- STDERR ---\n' + r3.stderr)
results.append('')

# git log for M5.12 md files
r4 = subprocess.run(['git', 'log', '--all', '--oneline', '--', 'docs/M5_12_CURRENT_STATE.md', 'docs/M5_12_MOTION_PROBE_VALIDATION.md'], capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
results.append('===== CMD: git log --all --oneline -- docs/M5_12_CURRENT_STATE.md docs/M5_12_MOTION_PROBE_VALIDATION.md =====')
results.append(f'RETURNCODE: {r4.returncode}')
results.append('--- STDOUT ---\n' + r4.stdout)
results.append('--- STDERR ---\n' + r4.stderr)
results.append('')

# git log for M5.12 tools
r5 = subprocess.run(['git', 'log', '--all', '--oneline', '--', 'tools/m512_*.py'], capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
results.append('===== CMD: git log --all --oneline -- tools/m512_*.py =====')
results.append(f'RETURNCODE: {r5.returncode}')
results.append('--- STDOUT ---\n' + r5.stdout)
results.append('--- STDERR ---\n' + r5.stderr)
results.append('')

# git ls-files for M5.12
r6 = subprocess.run(['git', 'ls-files', '--', 'docs/qa/m5-12/', 'docs/M5_12_CURRENT_STATE.md', 'docs/M5_12_MOTION_PROBE_VALIDATION.md', 'tools/m512_*.py'], capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
results.append('===== CMD: git ls-files -- docs/qa/m5-12/ docs/M5_12_CURRENT_STATE.md docs/M5_12_MOTION_PROBE_VALIDATION.md tools/m512_*.py =====')
results.append(f'RETURNCODE: {r6.returncode}')
results.append('--- STDOUT ---\n' + r6.stdout)
results.append('--- STDERR ---\n' + r6.stderr)
results.append('')

with open('phase_b_results.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(results))

print('Phase B complete. Saved to phase_b_results.txt')
