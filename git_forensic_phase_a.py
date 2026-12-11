import subprocess

cmds = [
    ['git', 'status', '--short', '--branch', '--untracked-files=all'],
    ['git', 'log', '--all', '--graph', '--decorate', '--oneline', '-30'],
    ['git', 'reflog', '--all', '--date=iso', '-50'],
    ['git', 'branch', '-avv'],
    ['git', 'tag', '-n'],
    ['git', 'stash', 'list'],
    ['git', 'diff', '--stat'],
    ['git', 'diff', '--cached', '--stat'],
    ['git', 'diff', '--name-status'],
]

results = {}
for cmd in cmds:
    r = subprocess.run(cmd, capture_output=True, cwd='D:\\AI-Motion-Studio-V2', encoding='utf-8', errors='replace')
    key = ' '.join(cmd[:2])
    results[key] = {
        'returncode': r.returncode,
        'stdout': r.stdout,
        'stderr': r.stderr,
    }

with open('git_forensic_phase_a.txt', 'w', encoding='utf-8') as f:
    for k, v in results.items():
        f.write(f'===== CMD: {k} =====\n')
        f.write(f'RETURNCODE: {v["returncode"]}\n')
        f.write('--- STDOUT ---\n')
        f.write(v['stdout'])
        f.write('\n--- STDERR ---\n')
        f.write(v['stderr'])
        f.write('\n\n')

print('Phase A complete. Output saved to git_forensic_phase_a.txt')
for k, v in results.items():
    print(f'  {k}: rc={v["returncode"]}')
