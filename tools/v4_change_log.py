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
- Laptop 1440 wide and phone 390 wide, whole page, with motion reduced (--motion: allowed, for effects that only
  run with motion; use with a page's hold mode in the address, such as index.html#br-hold) and the page scrolled through first so
  everything that fades in is shown. Saved small (JPEG) to <out>/img/<id>/.
- Red marks (owner, 24 Dec 2026: "make a red line at the places where there is a change so it's easy for me to
  identify"): the two full-page shots are lined up row by row (a block that moved down still matches), and every
  stretch that differs gets a red frame on both images, with a red bar in the left margin, before they are shrunk.
- <manifest> is the artifact's changes.js (read it first with the artifact tools, so earlier entries are kept).
  The entry with the same id is replaced, else added at the top.
"""
import argparse, json, os, re, shutil, socket, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT_JS = r"""
const {chromium} = require('playwright');
(async () => {
  const [base, jobs, motion] = [process.argv[2], JSON.parse(process.argv[3]), process.argv[4] === 'motion'];
  const b = await chromium.launch();
  for (const j of jobs) {
    const ctx = await b.newContext({viewport: {width: j.w, height: j.w < 600 ? 844 : 900}, reducedMotion: motion ? 'no-preference' : 'reduce',
                                    deviceScaleFactor: 1, isMobile: j.w < 600, hasTouch: j.w < 600});
    const p = await ctx.newPage();
    try {
      await p.goto(base + j.page, {waitUntil: 'networkidle', timeout: 45000}).catch(() => {});
      await p.evaluate(async () => {
        const H = () => document.documentElement.scrollHeight;
        for (let y = 0; y < H() && y < 40000; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); }
        scrollTo(0, 0); await new Promise(r => setTimeout(r, 600));
      });
      if (motion) await p.waitForTimeout(2500);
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


def shoot(ref, pages, widths, tmp, tag, motion=False):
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
        r = subprocess.run(["node", js, "http://127.0.0.1:%d" % port, json.dumps(jobs)] + (["motion"] if motion else []),
                           capture_output=True, text=True)
        sys.stdout.write(r.stdout + r.stderr)
    finally:
        srv.terminate()
        subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=ROOT)
    return jobs


def slug(page):
    return re.sub(r"[^a-z0-9]+", "-", page.lower().replace(".html", "")).strip("-")


def mark_zones(a_path, b_path, zones):
    """Extra red frames where a change is too faint or small for mark_changes to see (a few faint specks, a
    softened edge): zones are [x, y, w, h] in page pixels, drawn on both images."""
    from PIL import Image, ImageDraw
    Image.MAX_IMAGE_PIXELS = None
    for path in (a_path, b_path):
        if not os.path.exists(path):
            continue
        im = Image.open(path).convert("RGB")
        dr, t = ImageDraw.Draw(im), max(3, im.width // 360)
        for x, y, w, h in zones:
            dr.rectangle([x, y, min(im.width - 1, x + w), min(im.height - 1, y + h)], outline=(255, 0, 0), width=t)
            dr.rectangle([0, y, t * 2, min(im.height - 1, y + h)], fill=(255, 0, 0))
        im.save(path)


def mark_changes(a_path, b_path):
    """Red frames round what changed between two full-page shots (owner, 24 Dec 2026). The pages are cut into
    rows, each row summed up as how much ink (anything brighter than the dark ground) each 12 px cell holds (so the
    ground's texture never counts); the strips are lined up as sequences, so a block that only moved up or
    down matches; a changed stretch is kept only where some cell really differs, and its frame is cut to those
    columns. Returns the number of marked stretches."""
    import difflib
    import numpy as np
    from PIL import Image, ImageDraw
    Image.MAX_IMAGE_PIXELS = None
    if not (os.path.exists(a_path) and os.path.exists(b_path)):
        return 0
    A, B = Image.open(a_path).convert("RGB"), Image.open(b_path).convert("RGB")
    if A.width != B.width:
        return 0
    S, C = 1, 12

    def cells(img):
        # ink: what stands out from the dark ground (text, lines, photos), counted per cell; the ground's texture
        # and gradients sit below the threshold, so they never count
        g = np.asarray(img.convert("L"), dtype=np.int16)
        ink = (g > 105).astype(np.float32)
        h, w = (g.shape[0] // S) * S, (g.shape[1] // C) * C
        return ink[:h, :w].reshape(h // S, S, w // C, C).sum(axis=(1, 3))
    ca, cb = cells(A), cells(B)
    sa = [r.tobytes() for r in ca.astype(np.uint8)]
    sb = [r.tobytes() for r in cb.astype(np.uint8)]
    sm = difflib.SequenceMatcher(None, sa, sb, autojunk=False)
    marks = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or max(i2 - i1, j2 - j1) < 7:
            continue                          # a sliver: text that moved by a fraction of a pixel, not a change
        cols = None
        if i2 - i1 == j2 - j1:
            dif = np.abs(ca[i1:i2] - cb[j1:j2])
            hot = dif > 2
            if not hot.any():
                continue                      # only a shade's difference: texture or anti-aliasing, not a change
            rows = np.nonzero(hot.any(axis=1))[0]
            if len(rows) < 4:
                continue
            cols = np.nonzero(hot.any(axis=0))[0]
            i1, i2, j1, j2 = i1 + rows[0], i1 + rows[-1] + 1, j1 + rows[0], j1 + rows[-1] + 1
        marks.append([i1, i2, j1, j2, cols])
    merged = []
    for m in marks:
        if merged and m[0] - merged[-1][1] <= 24 and m[2] - merged[-1][3] <= 24:
            p = merged[-1]
            p[1], p[3] = max(p[1], m[1]), max(p[3], m[3])
            p[4] = None if p[4] is None or m[4] is None else np.union1d(p[4], m[4])
        else:
            merged.append(m)
    W, n = A.width, 0
    da, db = ImageDraw.Draw(A), ImageDraw.Draw(B)
    red, t = (255, 0, 0), max(3, W // 360)
    for i1, i2, j1, j2, cols in merged:
        x1, x2 = 0, W - 1
        if cols is not None and len(cols):
            x1, x2 = max(0, int(cols[0]) * C - 10), min(W - 1, (int(cols[-1]) + 1) * C + 10)
        for d, y1, y2, H in ((da, i1 * S, i2 * S, A.height), (db, j1 * S, j2 * S, B.height)):
            if y2 <= y1:              # nothing on this side (added or removed on the other): a line where it sits
                y = min(max(y1, 0), H - 1)
                d.rectangle([0, max(0, y - t), W - 1, min(H - 1, y + t)], fill=red)
                continue
            d.rectangle([x1, max(0, y1 - 6), x2, min(H - 1, y2 + 6)], outline=red, width=t)
            d.rectangle([0, max(0, y1 - 6), t * 2, min(H - 1, y2 + 6)], fill=red)
        n += 1
    A.save(a_path)
    B.save(b_path)
    return n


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
    a.add_argument("--motion", action="store_true",
                   help="shoot with motion allowed (for effects that are off under reduced motion; pair with a "
                        "page's hold mode, e.g. meteorology.html#air-hold#br-hold, so the still shows the effect)")
    a.add_argument("--zone", action="append", default=[],
                   help="[PAGE-SLUG@]WIDTH:x,y,w,h an extra red frame (page pixels) on that width's shots, for a change too faint "
                        "for the automatic frames; repeat as needed")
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
        shoot(o.before, pages, widths, tmp, "before", o.motion)
        shoot(o.after, pages, widths, tmp, "after", o.motion)
        for pg in pages:
            for w in widths:
                k = mark_changes(os.path.join(tmp, "before-%s-%d.png" % (slug(pg), w)), os.path.join(tmp, "after-%s-%d.png" % (slug(pg), w)))
                print("marked %s at %d: %d changed stretches" % (pg, w, k))
                zs = []
                for z in o.zone:                      # [page-slug@]WIDTH:x,y,w,h
                    who, _, spec = z.partition(":")
                    pslug, _, zw = who.rpartition("@")
                    if int(zw) == w and (not pslug or pslug == slug(pg)):
                        zs.append([int(v) for v in spec.split(",")])
                if zs:
                    mark_zones(os.path.join(tmp, "before-%s-%d.png" % (slug(pg), w)), os.path.join(tmp, "after-%s-%d.png" % (slug(pg), w)), zs)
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
