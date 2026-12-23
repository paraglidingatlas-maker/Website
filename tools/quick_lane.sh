#!/usr/bin/env bash
# Quick lane (owner, 16 Dec 2026): for style-only or one-line text pushes. Builds in a fresh worktree and runs
# the fast checks only (python3 tools/v4_gates.py --quick: no browser smoke test). Do NOT run ./check.sh here:
# its step 3 is the slow browser smoke test the owner agreed to skip for small changes.
# Usage: tools/quick_lane.sh   (from the repo root, with the change committed). Prints the worktree path;
# commit there, fast-forward your branch to it, then push to main.
set -euo pipefail
root=$(git rev-parse --show-toplevel)
wt="${TMPDIR:-/tmp}/atlas-quick-wt"
git -C "$root" worktree remove --force "$wt" 2>/dev/null || rm -rf "$wt"
git -C "$root" worktree add -q "$wt" HEAD
cd "$wt"
start=$(date +%s)
./build.sh > "$wt.build.log" 2>&1 || { tail -20 "$wt.build.log"; exit 1; }
python3 tools/v4_build.py > "$wt.v4build.log" 2>&1 || { tail -20 "$wt.v4build.log"; exit 1; }
# Keep the committed sitemap.xml (only lastmod moves with the clock) and the committed zh wording (a newer babel
# writes "2月1日 – 12日" for "2月1日至12日"); only the ?v= asset hashes change in zh/index.html.
git checkout -q -- sitemap.xml
python3 - <<'EOF'
import re, subprocess
p = 'prototypes/v4/zh/index.html'
new = open(p, encoding='utf-8').read()
old = subprocess.run(['git', 'show', 'HEAD:' + p], capture_output=True, text=True).stdout
if old:
    m = dict(re.findall(r'([\w./-]+)\?v=([0-9a-f]{8})', new))
    out = re.sub(r'([\w./-]+)\?v=([0-9a-f]{8})', lambda x: x.group(1) + '?v=' + m.get(x.group(1), x.group(2)), old)
    open(p, 'w', encoding='utf-8').write(out)
EOF
python3 tools/v4_gates.py --quick | tail -6
echo "quick lane done in $(( $(date +%s) - start ))s; worktree: $wt"
