#!/usr/bin/env python3
"""
Before-and-after screenshots for the owner's change log (owner, 23 Dec 2026: "for any visual change I want to see a
screenshot of before and after ... on record in a dedicated artifact ... irrespective of the build chat").

The log is one artifact, "Site changes: before and after" (docs/before-after.md has its link and the steps). Every
chat that makes a visual change adds an entry to it: this tool takes the screenshots and writes the entry into the
artifact's manifest (changes.js); the chat then republishes the new images and changes.js to the artifact.

    python3 tools/v4_change_log.py --before <git ref> --after <git ref> --id <entry id> \
        --title "Round 2: facts and words" --note "what changed, in plain words" --status preview \
        --chat "Website chat 36" --manifest <changes.js> --out <dir> index.html destinations/india.html ...

- Pages are paths under prototypes/v4 (index.html, destinations/india.html, knowledge-base/meteorology.html).
  Optional label: index.html=Home.
- Each ref is checked out into a temporary worktree (never touches your checkout) and served on a local port
  (8890-8899; never 8765). Pages are the committed built pages, so commit (and build) before taking "after".
- Laptop 1440 wide and phone 390 wide, whole page, with motion reduced and the page scrolled through first so
  everything that fades in is shown. Saved small (JPEG) to <out>/img/<id>/.
- <manifest> is the artifact's changes.js (read it first with the artifact tools, so earlier entries are kept).
  The entry with the same id is replaced, else added at the top.
"""
import argparse, json, os, re, shutil, socket, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT_JS = r"""
const {chromium} = require('playwright');
(async () => {
  const [base, jobs] = [process.argv[2], JSON.parse(process.argv[3])];
  const b = await chromium.launch();
  for (const j of jobs) {
    const ctx = await b.newContext({viewport: {width: j.w, height: j.w < 600 ? 844 : 900}, reducedMotion: 'reduce',
                                    deviceScaleFactor: 1, isMobile: j.w < 600, hasTouch: j.w < 600});
    const p = await ctx.newPage();
    try {
      await p.goto(base + j.page, {waitUntil: 'networkidle', timeout: 45000}).catch(() => {});
      await p.evaluate(async () => {
        const H = () => document.documentElement.scrollHeight;
        for (let y = 0; y < H() && y < 40000; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); }
        scrollTo(0, 0); await new Promise(r => setTimeout(r, 600));
      });
      await p.screenshot({path: j.out, fullPage: true, timeout: 60000});
      console.log('ok ' + j.out);
    } catch (e) { console.log('FAIL ' + j.page + ' ' + j.w + ': ' + e.message); }
    await ctx.close();
  }
  await b.close();
})();
"""


def free_port():
    for p in range(8890, 8900):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    raise SystemExit("no free port in 8890-8899")


def shoot(ref, pages, widths, tmp, tag):
    wt = os.path.join(tmp, "wt-" + tag)
    subprocess.run(["git", "worktree", "add", "-q", "--detach", wt, ref], cwd=ROOT, check=True)
    port = free_port()
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=wt,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        jobs = [{"page": "/prototypes/v4/" + pg, "w": w, "out": os.path.join(tmp, "%s-%s-%d.png" % (tag, slug(pg), w))}
                for pg in pages for w in widths]
        js = os.path.join(tmp, "shot.js")
        open(js, "w").write(SHOT_JS)
        r = subprocess.run(["node", js, "http://127.0.0.1:%d" % port, json.dumps(jobs)], capture_output=True, text=True)
        sys.stdout.write(r.stdout + r.stderr)
    finally:
        srv.terminate()
        subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=ROOT)
    return jobs


def slug(page):
    return re.sub(r"[^a-z0-9]+", "-", page.lower().replace(".html", "")).strip("-")


def shrink(src, dst, w):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    if not os.path.exists(src):
        return False
    im = Image.open(src).convert("RGB")
    tw = 720 if w >= 600 else 300
    im = im.resize((tw, max(1, int(im.height * tw / im.width))), Image.LANCZOS)
    if im.height > 14000:
        im = im.crop((0, 0, tw, 14000))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, quality=70, optimize=True)
    return True


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--before", required=True)
    a.add_argument("--after", required=True)
    a.add_argument("--id", required=True)
    a.add_argument("--title", required=True)
    a.add_argument("--note", default="")
    a.add_argument("--status", default="preview", choices=["preview", "live", "dropped"])
    a.add_argument("--chat", default="")
    a.add_argument("--date", default=time.strftime("%d %b %Y"))
    a.add_argument("--manifest", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--widths", default="1440,390")
    a.add_argument("pages", nargs="+")
    o = a.parse_args()
    pages, labels = [], {}
    for p in o.pages:
        pg, _, lab = p.partition("=")
        pages.append(pg)
        labels[pg] = lab or pg.replace(".html", "")
    widths = [int(x) for x in o.widths.split(",")]
    tmp = tempfile.mkdtemp(prefix="ba-")
    try:
        shoot(o.before, pages, widths, tmp, "before")
        shoot(o.after, pages, widths, tmp, "after")
        rows = []
        for pg in pages:
            row = {"page": pg, "label": labels[pg], "shots": {}}
            for w in widths:
                kind = "laptop" if w >= 600 else "phone"
                pair = {}
                for tag in ("before", "after"):
                    rel = "img/%s/%s-%s-%s.jpg" % (o.id, slug(pg), kind, tag)
                    if shrink(os.path.join(tmp, "%s-%s-%d.png" % (tag, slug(pg), w)), os.path.join(o.out, rel), w):
                        pair[tag] = rel
                row["shots"][kind] = pair
            rows.append(row)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    entries = []
    if os.path.exists(o.manifest):
        txt = open(o.manifest, encoding="utf-8").read()
        m = re.search(r"window\.CHANGES\s*=\s*(\[.*\])\s*;?\s*$", txt, re.S)
        entries = json.loads(m.group(1)) if m else []
    entry = {"id": o.id, "date": o.date, "chat": o.chat, "title": o.title, "note": o.note, "status": o.status,
             "before": o.before, "after": o.after, "pages": rows}
    entries = [e for e in entries if e.get("id") != o.id]
    entries.insert(0, entry)
    os.makedirs(os.path.dirname(os.path.abspath(o.manifest)), exist_ok=True)
    with open(o.manifest, "w", encoding="utf-8") as fh:
        fh.write("window.CHANGES = " + json.dumps(entries, ensure_ascii=False, indent=1) + ";\n")
    n = sum(len(v) for r in rows for v in r["shots"].values())
    print("entry %s: %d pages, %d images under %s; manifest %s (%d entries)" % (o.id, len(rows), n, o.out, o.manifest, len(entries)))


if __name__ == "__main__":
    main()
