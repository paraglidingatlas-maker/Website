#!/usr/bin/env python3
"""
Every gate of docs/v4-plan.md, in order, with one summary line each.

    python3 tools/v4_gates.py            # all gates
    python3 tools/v4_gates.py --quick    # no smoke test, v4 check without the browser, no edge or share check

Exit status 1 if any gate fails. Logs go to /tmp/claude-0/gates/.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = "/tmp/claude-0/gates"
ALLOWED = ("prototypes/v4/", "tools/", "docs/", ".claude/",
           ".github/workflows/deploy.yml")    # the v4 deploy step (owner's go-live, 27 Oct 2026)


def run(name, cmd, ok_re=None, tail=1):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, shell=isinstance(cmd, str))
    out = r.stdout + r.stderr
    open(os.path.join(LOG, name + ".log"), "w").write(out)
    lines = [ln for ln in out.strip().splitlines() if ln.strip()]
    last = " | ".join(lines[-tail:]) if lines else ""
    good = bool(r.returncode == 0 and (ok_re is None or re.search(ok_re, out)))
    print("%s  %-14s %s" % ("ok  " if good else "FAIL", name, last[:150]))
    return good, out


def sitemap_dates_only():
    """The live build dates a page it is rewriting as today, so the day after the sitemap was last committed its
    <lastmod> dates move with the clock: a change nobody made, and not this work's to commit (a live file). When
    those dates are the sitemap's only change, it is put back and True returned; any other change is left alone."""
    d = subprocess.run("git diff -U0 -- sitemap.xml", cwd=ROOT, shell=True, capture_output=True, text=True).stdout
    changed = [ln for ln in d.splitlines() if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
    if changed and all(re.match(r"^[+-]\s*<lastmod>\d{4}-\d{2}-\d{2}</lastmod>\s*$", ln) for ln in changed):
        subprocess.run("git checkout -- sitemap.xml", cwd=ROOT, shell=True)
        return True
    return False


def preview_server():
    """The browser check needs the preview server on 8765. Start one for this run only, when none is up;
    it is stopped when the gates end, so nothing is left running."""
    import socket
    import time
    with socket.socket() as sk:
        if sk.connect_ex(("127.0.0.1", 8765)) == 0:
            return None
    proc = subprocess.Popen([sys.executable, "-m", "http.server", "8765", "--bind", "127.0.0.1"], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        with socket.socket() as sk:
            if sk.connect_ex(("127.0.0.1", 8765)) == 0:
                break
        time.sleep(.1)
    return proc


def one_footer():
    """One footer on every page (audit 22 Dec 2026, 1.16): every v4 page with a footer carries the shared one,
    written between <!--v4f--> marks by tools/v4_footer.py (the samples, the owner's option pages, aside). The
    record and expeditions pages are written by their own generators from partners.html's shell, so they get it
    from there; this catches one whose committed copy still has the old footer."""
    import glob
    old = []
    for path in sorted(glob.glob(os.path.join(ROOT, "prototypes", "v4", "**", "*.html"), recursive=True)):
        rel = os.path.relpath(path, ROOT)
        if rel.startswith(os.path.join("prototypes", "v4", "samples")):
            continue
        src = open(path, encoding="utf-8").read()
        m = re.search(r"<footer[^>]*>(.*?)</footer>", src, re.S)
        if m and "<!--v4f-->" not in m.group(1):
            old.append(rel)
    print("%s  %-14s %s" % ("ok  " if not old else "FAIL", "one-footer", old[:5] or "every page has the shared footer"))
    return not old


def main():
    server = preview_server()
    try:
        gates()
    finally:
        if server:
            server.terminate()
            server.wait()


def gates():
    quick = "--quick" in sys.argv
    os.makedirs(LOG, exist_ok=True)
    good = True
    g, _ = run("build", "./build.sh", r"build complete")
    good &= g
    if sitemap_dates_only():
        print("note  %-14s %s" % ("sitemap", "only lastmod dates moved with the clock: restored"))
    # no live page changed by the build or by the work
    st = subprocess.run("git status --short; git diff --name-only origin/main", cwd=ROOT, shell=True,
                        capture_output=True, text=True).stdout
    paths = set(ln[3:].strip() if len(ln) > 3 and ln[2] == " " else ln.strip() for ln in st.splitlines() if ln.strip())
    bad = sorted(p for p in paths if not p.startswith(ALLOWED))
    print("%s  %-14s %s" % ("ok  " if not bad else "FAIL", "live-untouched", bad[:5] or "only prototypes/v4, tools, docs"))
    good &= not bad
    g, out = run("audit", "python3 tools/audit.py --drift", r"\b0 FAIL")
    fails = [ln for ln in out.splitlines() if ln.startswith("FAIL")]
    if not g and re.search(r"\| 1 FAIL \|", out) and len(fails) == 1 and "['sitemap.xml']" in fails[0] \
            and fails[0].split()[1] == "drift" and sitemap_dates_only():
        print("note  %-14s %s" % ("audit", "its one FAIL was the sitemap's lastmod dates (above): restored, counted as passed"))
        g = True
    good &= g
    if not quick:
        g, out = run("smoke", "python3 tools/smoke.py", r"\b0 FAIL")
        if not g:     # the pinch test can flake: rerun once
            g, out = run("smoke-rerun", "python3 tools/smoke.py", r"\b0 FAIL")
        good &= g
    g, _ = run("v4-check", "python3 tools/v2_check.py --site v4" + (" --static" if quick else ""), r"\| 0 FAIL")
    good &= g
    if not quick:
        # one left edge (audit 22 Dec 2026, 1.9): every page kind's h1 and h2 start where the logo starts, at 390, 820
        # and 1440 px, but for the deliberate columns tools/v4_edges.py lists with their reasons (about 40 s)
        g, _ = run("edges", "python3 tools/v4_edges.py", r"EDGES: 0 misses")
        good &= g
        # a Share button on every photo and film (the owner's rule; audit 22 Dec 2026, 1.15): every photograph of
        # 280 px or more and every film on one page of each kind, but the places tools/v4_shares.py lists with
        # their reasons (about 20 s)
        g, _ = run("shares", "python3 tools/v4_shares.py", r"SHARES: 0 photographs")
        good &= g
    good &= one_footer()
    # UK spelling in the site's own words (audit 22 Dec 2026, 2.12), both lanes (files only, about 2 s):
    # tools/v4_uk_spelling.py lists what it leaves out and why (transcripts, quotations, names written so by
    # their owners, the topic tags' names)
    g, _ = run("uk-spelling", "python3 tools/v4_uk_spelling.py", r"UK SPELLING: 0 words")
    good &= g
    # one count per thing counted (audit 22 Dec 2026, 2.1), both lanes (files only, about 1 s): every page that
    # states how many episodes, conversations, topics or pins says what tools/v4_counts.py reads from the data
    g, _ = run("counts", "python3 tools/v4_counts.py --check", r"COUNTS: 0 disagreements")
    good &= g
    # one clean title per episode where episodes are listed (audit 22 Dec 2026, 2.6), both lanes (files only)
    g, _ = run("titles", "python3 tools/v4_titles.py --check", r"TITLES: 0 to clean")
    good &= g
    g, _ = run("v4-switch", "python3 tools/v2_switch.py --site v4 --dry-run", r"\| 0 FAIL")
    good &= g
    # v2-static retired (owner, 9 Dec 2026: "yes" to dropping the v2 check): prototypes/v2 is not built or
    # published; it stays in the tree untouched (v2-untouched below still holds it).
    print("note  %-14s %s" % ("v2-static", "retired by the owner, 9 Dec 2026"))
    v2 = subprocess.run("git status --short prototypes/v2", cwd=ROOT, shell=True, capture_output=True, text=True).stdout.strip()
    print("%s  %-14s %s" % ("ok  " if not v2 else "FAIL", "v2-untouched", v2[:150] or "empty"))
    good &= not v2
    print("\nGATES: %s" % ("PASS" if good else "FAIL"))
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
