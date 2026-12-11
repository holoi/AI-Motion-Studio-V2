import os
import subprocess
from datetime import datetime

OUT = os.path.abspath("docs/qa/visual-review-01-preflight-correction/GIT_SNAPSHOT_AFTER.txt")


def run(*args):
    return subprocess.run(args, cwd=".", check=True, capture_output=True, text=True).stdout


parts = []
parts.append("AI-MOTION-STUDIO-V2 — GIT SNAPSHOT AFTER VISUAL REVIEW 01 PRE-FLIGHT CORRECTION")
parts.append(f"recorded_at: {datetime.now().astimezone().isoformat()}")
parts.append(f"branch: {run('git', 'branch', '--show-current').strip()}")
parts.append(f"head: {run('git', 'rev-parse', 'HEAD').strip()}")
parts.append("")
parts.append("## git status --short")
parts.append(run("git", "status", "--short"))
parts.append("## staged diff --stat")
parts.append(run("git", "diff", "--cached", "--stat"))
parts.append("## unstaged diff --stat")
parts.append(run("git", "diff", "--stat"))
parts.append("## tracked modified files")
parts.append(run("git", "diff", "--name-only"))
parts.append("## untracked count")
parts.append(run("git", "ls-files", "--others", "--exclude-standard").count("\n").__str__())
parts.append("")
parts.append("## new correction folder status")
parts.append(run("git", "status", "--short", "--", "docs/qa/visual-review-01-preflight-correction"))

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(parts))
print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")
