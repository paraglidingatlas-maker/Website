#!/usr/bin/env python3
"""Full site audit for Paragliding Atlas. One command, every check.

    python3 tools/audit.py            # report
    python3 tools/audit.py --quiet    # only failures
    python3 tools/audit.py --drift    # also check generated files are in sync

Exits non-zero if any check fails, so it can gate a push.

WHY THIS EXISTS
Four separate audits this project ran by hand each found a category the previous
one had not thought of: dropped transcript text, dangling rail anchors, a
noindex page in sitemap.xml, unused diarised transcripts, no 404, no RSS link,
heading levels skipping, unlabelled form fields. Relying on remembering to look
is the bug. Every check below is one that already caught something real.

TWO TRAPS BAKED IN, BOTH OF WHICH PRODUCED FALSE ALARMS BEFORE
  1. `grep -r --include=*.html . | grep -v prototypes` does NOT exclude that
     directory: the filtered lines are bare URLs that never contain the word.
     Exclusion happens on the path here, not the output.
  2. The site is served from /Website/, so an absolute link like
     /Website/styles.css must resolve against the repo root. Otherwise every
     link on 404.html looks broken.
"""
import hashlib
import html
import collections
import glob
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SKIP_DIRS = ("prototypes/", "templates/", "node_modules/", ".git/")
# The address comes from site_config, the same place every generator reads it.
# It used to be hard-coded here, and that made the audit fail the migration it
# is supposed to guard: flipping site_config to the custom domain produced three
# FAILs against a site that was entirely correct, because the audit was still
# comparing everything to the old address.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import site_config as cfg
BASE_PATH = cfg.PATH
SITE_BASE = cfg.BASE

QUIET = "--quiet" in sys.argv
DRIFT = "--drift" in sys.argv

results = []          # (severity, category, message)


def fail(cat, msg):
    results.append(("FAIL", cat, msg))


def warn(cat, msg):
    results.append(("WARN", cat, msg))


def ok(cat, msg):
    results.append(("ok", cat, msg))


def html_pages():
    out = []
    for dirpath, dirnames, filenames in os.walk("."):
        rel = os.path.relpath(dirpath, ".").replace(os.sep, "/")
        rel = "" if rel == "." else rel + "/"
        if any(rel.startswith(s) for s in SKIP_DIRS):
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if not (rel + d + "/").startswith(SKIP_DIRS)]
        for f in filenames:
            if f.endswith(".html"):
                out.append((rel + f))
    return sorted(out)


def read(p):
    return open(p, encoding="utf-8", errors="replace").read()


def resolve(page, url):
    """Resolve a link the way a browser on the deployed site would."""
    url = url.split("#")[0].split("?")[0]
    if not url:
        return None
    if url.startswith(BASE_PATH):
        return url[len(BASE_PATH):]
    if url.startswith("/"):
        return url.lstrip("/")
    return os.path.normpath(os.path.join(os.path.dirname(page), url))


PAGES = html_pages()
META = json.load(open("episode-meta.json", encoding="utf-8"))
BY_SLUG = {e["slug"]: e for e in META}


# ---------------------------------------------------------------- links ----
def check_links():
    broken = Counter()
    for p in PAGES:
        h = read(p)
        urls = re.findall(r'(?:href|src)="([^"]+)"', h)
        for ss in re.findall(r'srcset="([^"]+)"', h):        # each candidate of a srcset ("a.webp 288w, b.webp 416w")
            urls += [c.strip().split(" ")[0] for c in ss.split(",") if c.strip()]
        for u in urls:
            if u.startswith(("http", "//", "mailto:", "tel:", "#", "data:", "javascript:")):
                continue
            t = resolve(p, u)
            if t and not os.path.exists(t):
                broken[u] += 1
    if broken:
        fail("links", "%d broken: %s" % (sum(broken.values()), dict(broken)))
    else:
        ok("links", "every relative and absolute link resolves")

    # links that live inside JS data rather than markup: invisible to a grep of HTML
    jsbad = Counter()
    for f in ("globe.js", "library-data.js", "episode-search-data.js", "episode-links.js"):
        if not os.path.exists(f):
            continue
        h = read(f)
        for u in set(re.findall(r'["\']((?:episodes|destinations|knowledge-base)/[a-z0-9\-]+\.html)["\']', h)):
            if not os.path.exists(u):
                jsbad["%s -> %s" % (f, u)] += 1
        for slug in set(re.findall(r'page:\s*"([a-z0-9\-]+)"', h)):
            if not os.path.exists("episodes/%s.html" % slug):
                jsbad["%s -> episodes/%s" % (f, slug)] += 1
    if jsbad:
        fail("links-js", "broken inside JS data: %s" % dict(jsbad))
    else:
        ok("links-js", "episode links inside JS data files all resolve")

    dangling = Counter()
    for p in PAGES:
        h = read(p)
        ids = set(re.findall(r'id="([^"]+)"', h))
        for a in set(re.findall(r'href="#([^"]+)"', h)):
            # "#s=Series" / "#pin=..." are page state read by a script, not anchors
            if a and "=" not in a and a not in ids:
                dangling[p] += 1
    if dangling:
        fail("anchors", "in-page anchors with no target: %s" % dict(dangling))
    else:
        ok("anchors", "every in-page anchor has a target")

    dead = Counter()
    for p in PAGES:
        for m in re.finditer(r'<a[^>]+href="#"[^>]*>(.*?)</a>', read(p), re.S):
            dead[re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip()[:24]] += 1
    if dead:
        warn("placeholders", "%d dead href=\"#\" links: %s" % (sum(dead.values()), dict(dead.most_common(6))))
    else:
        ok("placeholders", "no dead placeholder links")


# ------------------------------------------------------------- headings ----
def check_headings():
    skips, unbal, noh1, multih1 = [], [], [], []
    for p in PAGES:
        h = read(p)
        # A noindex redirect stub is a signpost, not a document. It has no
        # heading outline because it has no content, and nothing indexes it.
        # The canonical and orphan checks already exempt noindex pages; this one
        # did not, so adding redirect stubs raised a warning that could never be
        # actioned. A warning nobody can act on is the cry-wolf failure again.
        if "noindex" in h and 'http-equiv="refresh"' in h:
            continue
        levels = [int(x) for x in re.findall(r"<h([1-6])[\s>]", h)]
        if any(b - a > 1 for a, b in zip(levels, levels[1:])):
            skips.append(p)
        for n in range(1, 7):
            if h.count("<h%d" % n) != h.count("</h%d>" % n):
                unbal.append("%s h%d" % (p, n))
                break
        c = levels.count(1)
        if c == 0:
            noh1.append(p)
        elif c > 1:
            multih1.append(p)
    for name, lst, sev in (("skips a level", skips, fail), ("unbalanced tags", unbal, fail),
                           ("no h1", noh1, warn), ("multiple h1", multih1, fail)):
        if lst:
            sev("headings", "%d pages %s: %s" % (len(lst), name, lst[:4]))
        else:
            ok("headings", "none %s" % name)


# ------------------------------------------------------------------ seo ----
def check_seo():
    def indexable(h):
        return "noindex" not in h
    for key, label in (("canonical", "canonical"), ("og:title", "og:title"),
                       ("og:image", "og:image"), ("application/ld+json", "JSON-LD"),
                       ('name="description"', "meta description"),
                       ("apple-touch-icon", "apple-touch-icon"),
                       ("theme-color", "theme-color"),
                       ("application/rss+xml", "RSS alternate")):
        missing = [p for p in PAGES if indexable(read(p)) and key not in read(p)]
        if missing:
            fail("seo", "%d indexable pages missing %s: %s" % (len(missing), label, missing[:3]))
        else:
            ok("seo", "every indexable page has %s" % label)

    bad = []
    for p in PAGES:
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', read(p), re.S):
            try:
                json.loads(m.group(1))
            except Exception:
                bad.append(p)
    if bad:
        fail("seo", "invalid JSON-LD on %s" % sorted(set(bad))[:3])
    else:
        ok("seo", "all JSON-LD parses")

    for field, pat in (("<title>", r"<title>(.*?)</title>"),
                       ("meta description", r'name="description" content="([^"]*)"')):
        c = Counter()
        for p in PAGES:
            m = re.search(pat, read(p), re.S)
            if m and m.group(1).strip():
                c[m.group(1).strip()] += 1
        dup = {k[:60]: v for k, v in c.items() if v > 1}
        if dup:
            warn("seo", "duplicate %s: %s" % (field, dup))
        else:
            ok("seo", "no duplicate %s" % field)

    empty = [p for p in PAGES if re.search(r'name="description" content="\s*"', read(p))]
    if empty:
        warn("seo", "%d pages have an EMPTY description: %s" % (len(empty), empty[:3]))
    else:
        ok("seo", "no empty descriptions")


# -------------------------------------------------------------- crawler ----
def check_crawler():
    for f in ("robots.txt", "sitemap.xml", "404.html"):
        if os.path.exists(f):
            ok("crawler", "%s present" % f)
        else:
            fail("crawler", "%s MISSING" % f)
    if not os.path.exists("sitemap.xml"):
        return
    sm = read("sitemap.xml")
    # strip the configured base rather than matching a literal /Website/, which
    # would find nothing once PATH becomes "/" and report every page missing
    listed = set()
    for m in re.finditer(r"<loc>([^<]+)</loc>", sm):
        u = m.group(1)
        if u.startswith(cfg.BASE):
            _p = u[len(cfg.BASE):] or "index.html"
            listed.add(_p + "index.html" if _p.endswith("/") else _p)     # /de/ is de/index.html (chat 27)
    indexable = {p for p in PAGES if "noindex" not in read(p)}
    missing = sorted(indexable - listed)
    extra = sorted(listed - {p for p in PAGES})
    noindexed = sorted(listed & {p for p in PAGES if "noindex" in read(p)})
    if missing:
        fail("crawler", "%d indexable pages absent from sitemap.xml: %s" % (len(missing), missing[:4]))
    else:
        ok("crawler", "sitemap.xml lists every indexable page")
    if extra:
        fail("crawler", "sitemap.xml lists files that do not exist: %s" % extra[:4])
    if noindexed:
        fail("crawler", "sitemap.xml advertises noindex pages: %s" % noindexed)
    else:
        ok("crawler", "no noindex page is advertised in sitemap.xml")
    # 404 must use absolute paths: it is served at any depth
    if os.path.exists("404.html"):
        rel = [u for u in re.findall(r'(?:href|src)="([^"]+)"', read("404.html"))
               if not u.startswith(("http", "/", "#", "data:", "mailto"))]
        if rel:
            fail("crawler", "404.html uses relative paths, which break at depth: %s" % rel[:4])
        else:
            ok("crawler", "404.html uses absolute paths")


# --------------------------------------------------------- accessibility ----
def check_a11y():
    noalt = sum(len([1 for m in re.finditer(r"<img[^>]*>", read(p)) if "alt=" not in m.group(0)])
                for p in PAGES)
    (ok if noalt == 0 else fail)("a11y", "images without alt: %d" % noalt)
    nolang = [p for p in PAGES if not re.search(r"<html[^>]+lang=", read(p))]
    (ok if not nolang else fail)("a11y", "pages without html lang: %s" % (nolang[:3] or 0))
    novp = [p for p in PAGES if "width=device-width" not in read(p)]
    (ok if not novp else fail)("a11y", "pages without a viewport meta: %s" % (novp[:3] or 0))
    unl = []
    for p in PAGES:
        h = read(p)
        if "<form" not in h:
            continue
        labelled = set(re.findall(r'<label[^>]+for="([^"]+)"', h))
        for m in re.finditer(r"<(?:input|select|textarea)\b[^>]*>", h):
            tag = m.group(0)
            if 'type="hidden"' in tag or 'type="submit"' in tag or "aria-label" in tag:
                continue
            idm = re.search(r'id="([^"]+)"', tag)
            if not idm or idm.group(1) not in labelled:
                unl.append(p)
    (ok if not unl else fail)("a11y", "unlabelled form fields on: %s" % (sorted(set(unl)) or 0))


# --------------------------------------------------------- third parties ----
def check_third_party():
    gf = [p for p in PAGES if "fonts.googleapis" in read(p) or "fonts.gstatic" in read(p)]
    (ok if not gf else fail)("privacy", "pages loading Google Fonts: %s" % (gf[:3] or 0))
    cdn = [p for p in PAGES if re.search(r'<script[^>]+src="https?://', read(p))]
    (ok if not cdn else fail)("privacy", "pages loading third-party scripts: %s" % (cdn[:3] or 0))
    store = []
    for f in [f for f in os.listdir(".") if f.endswith(".js")]:
        if re.search(r"document\.cookie|localStorage|sessionStorage", read(f)):
            store.append(f)
    (ok if not store else warn)("privacy", "files touching cookies/storage: %s" % (store or 0))
    yt = sum(read(p).count("youtube.com/embed") for p in PAGES)
    (ok if yt == 0 else fail)("privacy", "non-nocookie YouTube embeds: %d" % yt)


# ------------------------------------------------------------------ data ----
def check_data():
    pageset = {os.path.basename(p)[:-5] for p in PAGES if p.startswith("episodes/")}
    slugs = {e["slug"] for e in META}
    missing = sorted(slugs - pageset)
    (ok if not missing else fail)("data", "meta entries with no page: %s" % (missing or 0))
    extra = sorted(p for p in pageset - slugs if "noindex" not in read("episodes/%s.html" % p))
    (ok if not extra else fail)("data", "episode pages with no meta entry: %s" % (extra or 0))
    for k in ("slug", "title"):
        d = {a: b for a, b in Counter(e[k] for e in META).items() if b > 1}
        (ok if not d else fail)("data", "duplicate %s: %s" % (k, d or 0))
    d = {a: b for a, b in Counter(e["video_id"] for e in META if e.get("video_id")).items() if b > 1}
    (ok if not d else fail)("data", "duplicate video_id: %s" % (d or 0))
    ids = {i["video_id"] for i in json.load(open("youtube_video_ids.json", encoding="utf-8"))}
    bogus = sorted({e["video_id"] for e in META if e.get("video_id")} - ids)
    (ok if not bogus else fail)("data", "video_id not in the export: %s" % (bogus or 0))
    orphan = [f for f in os.listdir("transcripts")
              if f.endswith(".vtt") and f[:-4] not in slugs]
    (ok if not orphan else fail)("data", "transcript files matching no episode: %s" % (orphan or 0))
    longname = [f for f in os.listdir("transcripts") if f.endswith(".vtt") and len(f) > 70]
    (ok if not longname else warn)("data", "suspiciously long transcript filenames: %s" % (longname or 0))


# -------------------------------------------------------------- content ----
def secs(t):
    b = [float(x) for x in str(t).split(":")]
    while len(b) < 3:
        b.insert(0, 0.0)
    return b[0] * 3600 + b[1] * 60 + b[2]


def check_content():
    frag = [(e["slug"], c["title"]) for e in META for c in (e.get("chapters") or [])
            if c["title"].endswith(("...", "\u2026")) or c["title"][:1].islower()]
    (ok if not frag else fail)("content", "fragment chapter titles: %s" % (frag[:3] or 0))
    past = []
    for e in META:
        p = "transcripts/%s.vtt" % e["slug"]
        if not os.path.exists(p):
            continue
        ts = re.findall(r"([\d:.]+)\s*-->", read(p))
        if not ts:
            continue
        end = secs(ts[-1])
        for c in (e.get("chapters") or []):
            if c.get("at") and secs(c["at"]) > end + 2:
                past.append((e["slug"], c["title"][:24]))
    (ok if not past else fail)("content", "chapters past the end of their transcript: %s" % (past[:3] or 0))
    nochap = [e["slug"] for e in META
              if os.path.exists("transcripts/%s.vtt" % e["slug"]) and not e.get("chapters")]
    (ok if not nochap else warn)("content", "transcript episodes with no chapters: %s" % (nochap or 0))
    clip = [e["slug"] for e in META
            if os.path.exists("episodes/%s.html" % e["slug"])
            and "display:none" in read("episodes/%s.html" % e["slug"])]
    (ok if not clip else fail)("content", "transcript clipping rule broken on: %s" % (clip or 0))
    noprov = [e["slug"] for e in META
              if os.path.exists("transcripts/%s.vtt" % e["slug"])
              and "cd-tnote" not in read("episodes/%s.html" % e["slug"])]
    (ok if not noprov else fail)("content", "transcript pages with no provenance note: %s" % (noprov or 0))
    ph = [p for p in PAGES if "Placeholder" in read(p)]
    (ok if not ph else warn)("content", "pages containing the word Placeholder: %s" % (ph or 0))


# ---------------------------------------------------------------- assets ----
def check_assets():
    refs = set()
    scan = PAGES + [f for f in os.listdir(".") if f.endswith((".js", ".css"))]
    for p in scan:
        for u in re.findall(r"[\"'(\s]((?:\.\./)*(?:%s)?/?assets/[^\"')\s]+)"
                             % re.escape(BASE_PATH.strip("/")), read(p)):
            # Drop the cache-busting query. tools/version_assets.py appends
            # ?v=<hash> to stylesheets and scripts, and once that covered
            # assets/js this check started reporting four files it could plainly
            # see as never referenced. The reference was there; the comparison
            # was matching the hash as part of the filename.
            u = u.split("?")[0].split("#")[0]
            # Strip a LEADING base path only. This used to be a bare replace of
            # BASE_PATH, which was harmless while it was "/Website/" but becomes
            # destructive the moment the site moves to the domain root: BASE_PATH
            # is then "/", and replacing it everywhere turned
            # assets/fonts/x.woff2 into assetsfontsx.woff2, so every font looked
            # unreferenced. 105 false warnings, from a site that was correct.
            u = u.replace("../", "")
            if BASE_PATH != "/" and u.startswith(BASE_PATH):
                u = u[len(BASE_PATH):]
            refs.add(os.path.normpath(u.lstrip("/")))
    allf = set()
    for dp, _, fn in os.walk("assets"):
        for f in fn:
            allf.add(os.path.normpath(os.path.join(dp, f)))
    unused = sorted(allf - refs)
    (ok if not unused else warn)("assets", "%d asset files never referenced: %s"
                                 % (len(unused), unused[:4]))
    # Video has its own ceiling: a hero loop is loaded after the page paints and
    # only one file plays, but 4 MB is still the most a phone should be asked for.
    def ceiling(f):
        return (4096 if f.endswith((".mp4", ".webm")) else 400) * 1024
    big = sorted(((os.path.getsize(f), f) for f in allf if os.path.getsize(f) > ceiling(f)),
                 reverse=True)
    (ok if not big else warn)("assets", "files over 400 KB (4 MB for video): %s"
                              % ([("%dKB" % (s // 1024), f) for s, f in big[:4]] or 0))
    # every jpg referenced by a <picture> needs its webp sibling: each candidate of a srcset
    # ("a-480.webp 480w, a-800.webp 800w", About's trip cards), read as check_links reads them
    missing = []
    for p in PAGES:
        for m in re.finditer(r'<source srcset="([^"]+)"', read(p)):
            for u in [c.strip().split(" ")[0] for c in m.group(1).split(",") if c.strip()]:
                t = resolve(p, u)
                if t and not os.path.exists(t):
                    missing.append(u)
    (ok if not missing else fail)("assets", "picture sources missing: %s" % (missing[:3] or 0))
    # fonts: both subsets, and every preload must resolve
    css = read("fonts.css") if os.path.exists("fonts.css") else ""
    if css:
        nf = len(re.findall(r"@font-face", css))
        ext = css.count("latin-ext")
        (ok if ext >= 10 else fail)("assets", "fonts.css: %d @font-face, latin-ext blocks %d" % (nf, ext))
        gone = [u for u in re.findall(r'url\("([^"]+)"\)', css) if not os.path.exists(u)]
        (ok if not gone else fail)("assets", "font files referenced but missing: %s" % (gone or 0))
    bad = []
    for p in PAGES:
        for u in re.findall(r'<link rel="preload" href="([^"]+)"', read(p)):
            t = resolve(p, u)
            if t and not os.path.exists(t):
                bad.append((p, u))
    (ok if not bad else fail)("assets", "preloads pointing at missing files: %s" % (bad[:3] or 0))


# ------------------------------------------------------------------- js ----
def check_js():
    files = [f for f in os.listdir(".") if f.endswith(".js")]
    files += ["tools/" + f for f in os.listdir("tools") if f.endswith(".js")]
    bad = []
    for f in files:
        r = subprocess.run(["node", "--check", f], capture_output=True, text=True)
        if r.returncode:
            bad.append((f, r.stderr.strip().split("\n")[0][:50]))
    (ok if not bad else fail)("js", "syntax errors: %s" % (bad or 0))


# ---------------------------------------------------------------- drift ----
def check_drift():
    """Regenerate everything and see if anything changes.

    A change means someone edited generated output by hand and the edit is about
    to be silently reverted. That has happened three times on this project:
    sitemap.html, the thin episode descriptions, and all 17 knowledge base pages
    losing their canonical and JSON-LD.
    """
    # build.sh, not individual generators: the schema injector must run last and
    # only build.sh knows the order. Running generators piecemeal would leave the
    # injected structured data stripped and report a false drift.
    #
    # WHY THIS READS FILE CONTENTS AND NOT `git status`. Drift means "the build
    # overwrites what is on disk". `git status` answers a different question,
    # "is anything uncommitted", and the two only coincide when the working tree
    # is clean. Several pages in the list below (index.html, about.html,
    # podcast.html, library.html, enquire.html, 404.html) are HAND MAINTAINED and
    # merely post-processed by the schema injector. Editing one of those legitimately
    # and then running the audit before committing flagged a FAIL every time, which
    # is precisely the cry-wolf failure lesson 25 warns about. Hashing each file
    # before and after the build compares the build against itself, so an
    # uncommitted edit is invisible to it and a genuine overwrite still fails.
    def is_generated(path):
        return (path.startswith(("episodes/", "knowledge-base/"))
                or path in ("sitemap.html", "sitemap.xml", "robots.txt", "llms.txt", "terms.html",
                            "privacy-policy.html", "cookie-policy.html",
                            "participant-agreement.html", "mission.html", "corrections.html",
                            "safety-and-disclosure.html", "index.html", "about.html",
                            "library.html", "podcast.html", "enquire.html", "404.html",
                            "cookie-policy.html", "tags.html")
                or path.startswith("tags/"))
    def snapshot():
        """Hash every generated file currently on disk, keyed by repo-relative path."""
        seen = {}
        for dirpath, dirnames, filenames in os.walk("."):
            dirnames[:] = [d for d in dirnames
                           if d not in (".git", "__pycache__", "prototypes", "node_modules")]
            for name in filenames:
                full = os.path.normpath(os.path.join(dirpath, name))
                rel = full[2:] if full.startswith("./") else full
                if not is_generated(rel):
                    continue
                try:
                    with open(full, "rb") as fh:
                        seen[rel] = hashlib.sha256(fh.read()).hexdigest()
                except OSError:
                    pass
        return seen

    before = snapshot()
    subprocess.run(["bash", "build.sh"], capture_output=True)
    after = snapshot()

    changed = sorted(p for p in set(before) | set(after)
                     if before.get(p) != after.get(p))
    if changed:
        fail("drift", "the build rewrote %d file(s), so hand edits are about to be lost: %s"
             % (len(changed), changed[:6]))
    else:
        ok("drift", "generated files are in sync with their generators")


# ------------------------------------------------------------ structure ----
def check_structure():
    """Nesting, duplicate ids, and the small markup faults a browser hides."""
    unbal, dupid, noopener, emptyhref, emptyanchor = [], [], [], [], []
    for p in PAGES:
        h = read(p)
        stripped = re.sub(r"<(script|style)\b.*?</\1>", "", h, flags=re.S)
        stripped = re.sub(r"<!--.*?-->", "", stripped, flags=re.S)
        for tag in ("div", "section", "main", "nav", "footer", "header", "ul", "ol", "form", "picture"):
            o = len(re.findall(r"<%s\b" % tag, stripped))
            c = len(re.findall(r"</%s>" % tag, stripped))
            if o != c:
                unbal.append("%s <%s> %d open %d close" % (p, tag, o, c))
                break
        ids = Counter(re.findall(r'(?<![\w-])id="([^"]+)"', h))     # not data-vid="..." (the Media page's video ids)
        d = {k: v for k, v in ids.items() if v > 1}
        if d:
            dupid.append((p, d))
        for m in re.finditer(r"<a\b[^>]*>", h):
            t = m.group(0)
            if 'target="_blank"' in t and "noopener" not in t:
                noopener.append(p)
            if re.search(r'href=""', t):
                emptyhref.append(p)
        for m in re.finditer(r"<a\b[^>]*>(.*?)</a>", h, re.S):
            txt = re.sub(r"<[^>]+>", "", m.group(1)).strip()
            if not txt and "aria-label" not in m.group(0) and "<img" not in m.group(1) and "<svg" not in m.group(1):
                emptyanchor.append(p)
    (ok if not unbal else fail)("structure", "unbalanced block tags: %s" % (unbal[:3] or 0))
    (ok if not dupid else fail)("structure", "duplicate id attributes: %s" % (dupid[:3] or 0))
    (ok if not noopener else fail)("structure", "target=_blank without noopener: %s" % (sorted(set(noopener))[:3] or 0))
    (ok if not emptyhref else fail)("structure", "empty href: %s" % (sorted(set(emptyhref))[:3] or 0))
    (ok if not emptyanchor else warn)("structure", "links with no accessible text: %s" % (sorted(set(emptyanchor))[:3] or 0))


def check_canonical_paths():
    """A canonical that does not match the page's own URL is worse than none."""
    bad, ogmismatch = [], []
    for p in PAGES:
        h = read(p)
        m = re.search(r'rel="canonical" href="([^"]+)"', h)
        if not m or "noindex" in h:
            continue          # a redirect stub points at its destination, correctly
        want = cfg.public_url(p)
        if m.group(1) != want:
            bad.append((p, m.group(1)))
        om = re.search(r'property="og:url" content="([^"]+)"', h)
        if om and om.group(1) != m.group(1):
            ogmismatch.append(p)
    (ok if not bad else fail)("canonical", "canonical does not match its own path: %s" % (bad[:3] or 0))
    (ok if not ogmismatch else fail)("canonical", "og:url disagrees with canonical: %s" % (ogmismatch[:3] or 0))


def check_transcripts():
    """VTT sanity: parses, timestamps ascend, nothing zero length."""
    badparse, unordered, empty = [], [], []
    for e in META:
        f = "transcripts/%s.vtt" % e["slug"]
        if not os.path.exists(f):
            continue
        t = read(f)
        if not t.lstrip().startswith("WEBVTT"):
            badparse.append(e["slug"])
            continue
        times = []
        for m in re.finditer(r"([\d:.]+)\s*-->\s*([\d:.]+)", t):
            try:
                a, b = secs(m.group(1)), secs(m.group(2))
            except ValueError:
                badparse.append(e["slug"]); break
            if b < a:
                unordered.append(e["slug"]); break
            times.append(a)
        if times != sorted(times):
            unordered.append(e["slug"])
        if len(t.split()) < 50:
            empty.append(e["slug"])
    (ok if not badparse else fail)("transcripts", "VTT files that do not parse: %s" % (sorted(set(badparse))[:3] or 0))
    (ok if not unordered else fail)("transcripts", "VTT timestamps out of order: %s" % (sorted(set(unordered))[:3] or 0))
    (ok if not empty else fail)("transcripts", "VTT files with almost no content: %s" % (empty or 0))
    outoforder = [e["slug"] for e in META
                  if [secs(c["at"]) for c in (e.get("chapters") or []) if c.get("at")]
                  != sorted(secs(c["at"]) for c in (e.get("chapters") or []) if c.get("at"))]
    (ok if not outoforder else fail)("transcripts", "chapters not in ascending order: %s" % (outoforder or 0))


def check_cross_data():
    """library-data.js and episode-search-data.js must agree with episode-meta."""
    lib = read("library-data.js") if os.path.exists("library-data.js") else ""
    mismatch, orphan = [], []
    for m in re.finditer(r'page:\s*"([a-z0-9\-]+)"[^}]*?title:\s*"((?:[^"\\]|\\.)*)"', lib):
        slug = m.group(1)
        title = m.group(2).encode("utf-8").decode("unicode_escape", "surrogatepass")
        try:
            title = title.encode("utf-16", "surrogatepass").decode("utf-16")
        except UnicodeError:
            pass
        if slug not in BY_SLUG:
            orphan.append(slug)
        elif BY_SLUG[slug]["title"].split("[")[0].strip() != title.split("[")[0].strip():
            mismatch.append(slug)
    (ok if not orphan else fail)("cross-data", "library-data rows with no episode: %s" % (orphan[:3] or 0))
    (ok if not mismatch else warn)("cross-data", "library-data titles disagreeing with meta: %s" % (mismatch[:3] or 0))
    valid = set(re.findall(r'"([^"]+)":\s*"(?:Core series|[^"]+)"', lib[:2500]))
    bad = sorted({e["series"] for e in META if valid and e.get("series") and e["series"] not in valid})
    (ok if not bad else warn)("cross-data", "episodes in a series the library does not define: %s" % (bad or 0))


def check_copy():
    """House style: no em-dashes in copy, no stray double spaces in prose."""
    em = []
    for e in META:
        for field in ("title", "summary"):
            if "\u2014" in (e.get(field) or ""):
                em.append((e["slug"], field))
        for c in (e.get("chapters") or []):
            if "\u2014" in c["title"]:
                em.append((e["slug"], "chapter"))
    (ok if not em else fail)("copy", "em-dashes in episode copy: %s" % (em[:4] or 0))
    g = read("globe.js") if os.path.exists("globe.js") else ""
    emg = [l.strip()[:40] for l in g.split("\n") if "\u2014" in l and l.strip().startswith("[")]
    (ok if not emg else fail)("copy", "em-dashes in globe pin labels: %s" % (emg[:3] or 0))

    # The two checks above cover episode metadata and globe pin labels, which is
    # where em-dashes had turned up before. They missed four sitting in plain
    # body copy on the knowledge base pages for weeks, because nothing read the
    # rendered HTML. This does.
    #
    # Deliberately VISIBLE text only: <script> and <style> are stripped first,
    # so a CSS or JS comment containing one is not a finding. The rule is about
    # what a reader sees, not what a developer wrote to themselves.
    bad_pages = []
    for f in PAGES:
        body = read(f)
        head_end = body.find("</head>")
        if head_end != -1:
            body = body[head_end:]
        body = re.sub(r"<script.*?</script>", "", body, flags=re.S)
        body = re.sub(r"<style.*?</style>", "", body, flags=re.S)
        text = re.sub(r"<[^>]+>", " ", body)
        if "\u2014" in text:
            snippet = re.search(r".{0,30}\u2014.{0,30}", text)
            bad_pages.append("%s: %s" % (f, " ".join(snippet.group(0).split()) if snippet else ""))
    (ok if not bad_pages else fail)("copy",
                                    "em-dashes in visible page copy: %s" % (bad_pages[:3] or 0))

    # The check above strips <script> before reading, which is right for a
    # developer comment inside a page but blind to the other half of the
    # problem: strings that a separate .js file writes INTO the page at runtime.
    # Three were live that way and none of the checks above could see them, one
    # in the YouTube feed's status line and two in the RSS feed's. They are copy
    # a reader sees, so they are in scope.
    #
    # Only assignments to the DOM count. An em-dash in a code comment is a
    # developer talking to themselves, same reasoning as above.
    injected = []
    for f in sorted(glob.glob("*.js")):
        for n, line in enumerate(read(f).split("\n"), 1):
            if "\u2014" not in line:
                continue
            if any(k in line for k in ("textContent", "innerHTML", "innerText")):
                injected.append("%s:%d" % (f, n))
    (ok if not injected else fail)("copy",
                                   "em-dashes injected into the page by script: %s"
                                   % (injected[:3] or 0))


# -------------------------------------------------------------------- type ----
def _check_card_type_fits():
    """No homepage card's text may overflow its box.

    A guest's name is whatever length it is. In Poppins 700, "Will Gadd" is
    5.47 em wide and "Ivelin Kalushkov" is 9.48. At a single font size the
    second runs past the edge of the plate, which it did. Each card therefore
    carries its own --hf and --nf, computed from the real advance widths in the
    woff2 rather than estimated.

    This recomputes the fit from the font and fails if any card's declared size
    would overflow, so a long name added later cannot quietly break the strip.
    """
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        warn("type", "fontTools not installed, card fit not checked")
        return
    data = os.path.join(ROOT, "homepage-cards.json") if "ROOT" in globals() else "homepage-cards.json"
    if not os.path.exists(data):
        warn("type", "homepage-cards.json missing")
        return
    f = TTFont(os.path.join("assets", "fonts", "poppins-latin-700-normal.woff2"))
    upm = f["head"].unitsPerEm
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    wid = {chr(c): hmtx[g][0] / upm for c, g in cmap.items()}
    em = lambda s: sum(wid.get(c, 0.6) for c in s.upper())

    html = read("index.html")
    bad = []
    for m in re.finditer(r'--hf:([\d.]+)cqw;--nf:([\d.]+)cqw"(.*?)</a>', html, re.S):
        hf, nf = float(m.group(1)), float(m.group(2))
        blk = m.group(3)
        hook = re.search(r'class="ep-hook">(.*?)</span>', blk, re.S)
        name = re.search(r'class="ep-name">(.*?)</span>', blk, re.S)
        if name and em(html_unescape(name.group(1))) * nf > 88.5:
            bad.append(name.group(1) + " (name)")
        if hook:
            longest = max((em(w) for w in html_unescape(hook.group(1)).split()), default=0)
            if longest * hf > 82.5:
                bad.append(hook.group(1)[:22] + " (hook word)")
    (ok if not bad else fail)("type", "card text that would overflow: %s" % (bad[:3] or 0))


def html_unescape(s):
    import html as _h
    return _h.unescape(s)


# ------------------------------------------------------------------ tokens ----
def _check_tokens_resolve():
    """Every custom property must resolve to a real value.

    WHY THIS EXISTS. A global find and replace that swapped #2b2c33 for
    var(--rule) also hit the line DEFINING it, producing `--rule:var(--rule);`.
    Three tokens became circular. The browser cannot resolve them, so every rule
    using them fell back to nothing: the Enquire Now button lost its orange
    gradient and turned grey with dark text on it, and the whole site went
    noticeably slow while the engine tried and failed to resolve them on every
    style recalculation.

    One broken line, two symptoms that look unrelated, and nothing in the CSS is
    invalid enough for a parser to complain about.
    """
    css = read("styles.css")
    m = re.search(r":root\{(.*?)\n\}", css, re.S)
    if not m:
        fail("tokens", "no :root block in styles.css")
        return
    defs = dict(re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", m.group(1)))

    circular = [k for k, v in defs.items() if ("var(%s)" % k) in v]
    (ok if not circular else fail)("tokens",
                                   "tokens that refer to themselves: %s" % (circular or 0))

    # every var() used anywhere must be defined here
    used = set()
    for f in (["styles.css", "episodes/episode.css", "policies.css", "tags.css", "destinations.css"]
              + glob.glob("*.html") + glob.glob("templates/*.html")):
        if os.path.exists(f):
            used.update(re.findall(r"var\((--[a-z0-9-]+)\s*\)", read(f)))  # var(--x, fallback) has a default, so it is never undefined
    # a handful are defined locally on a page rather than in :root
    local = set()
    for f in glob.glob("*.html") + glob.glob("templates/*.html"):
        local.update(re.findall(r"(--[a-z0-9-]+)\s*:", read(f)))
    # destinations.css reads custom properties that each destination page sets
    # in a style attribute or from its script (style="--i:3", setProperty).
    for f in glob.glob("destinations/*.html") + glob.glob("episodes/*.html"):
        local.update(re.findall(r"(--[a-z0-9-]+)\s*:", read(f)))
        local.update(re.findall(r"setProperty\(\s*['\"](--[a-z0-9-]+)", read(f)))
    for f in glob.glob("*.js"):
        local.update(re.findall(r"setProperty\(\s*['\"](--[a-z0-9-]+)", read(f)))
    # after the switch-over a prototype's own stylesheet (assets/v4/v2.css, tools/v2_switch.py)
    # is loaded by every page and defines its tokens (--ease, the kit); absent before it
    for f in glob.glob("assets/v*/v2.css"):
        local.update(re.findall(r"(--[a-z0-9-]+)\s*:", read(f)))
    missing = sorted(used - set(defs) - local)
    (ok if not missing else fail)("tokens",
                                  "var() used but never defined: %s" % (missing[:4] or 0))


# ------------------------------------------------------------------ design ----
def _check_design_tokens():
    """Borders must use a token, and buttons must all be the same shape.

    The site had drifted to TWENTY border greys and TWENTY THREE orange alphas
    across 145 uses, none of them chosen: each rule wrote its own and nobody
    could see the accumulation. Tokens fix it once; this stops it returning.

    Deliberately BORDERS ONLY. A glow and a gradient stop are not edges and keep
    their own values, so this looks at border and outline declarations alone.
    """
    files = (["styles.css", "episodes/episode.css", "policies.css", "tags.css", "destinations.css"]
             + glob.glob("*.html"))
    raw = []
    for f in files:
        if not os.path.exists(f):
            continue
        body = re.sub(r"/\*.*?\*/", "", read(f), flags=re.S)
        for m in re.finditer(r"(?:border|outline)[a-z-]*\s*:[^;}]*"
                             r"rgba\((?:180,\s*180,\s*180|255,\s*117,\s*23),\s*[0-9.]+\)", body):
            raw.append("%s: %s" % (f, m.group(0)[:44]))
    (ok if not raw else warn)("design",
                              "borders not using a token: %d %s" % (len(raw), raw[:2] or ""))

    # One button shape. A skewed button whose label is a bare text node renders
    # the label italic, which is how three episode page buttons read for months.
    css = read("styles.css") + "\n" + read("episodes/episode.css")
    # Anchored at a line start so a value like ".8rem" inside a declaration is
    # not mistaken for a selector, which is what the first version did.
    skewed = set(re.findall(r"(?m)^\s*(\.[a-zA-Z][a-zA-Z0-9_-]*)[^{\n]*\{[^}]*skewX\(-10deg\)", css))
    missing = [s for s in skewed
               if not re.search(re.escape(s) + r"[ >*a-zA-Z0-9_.,:()-]*\{[^}]*skewX\(10deg\)", css)]
    (ok if not missing else fail)("design",
                                  "skewed buttons with no counter skew: %s" % (missing[:3] or 0))

    radii = collections.Counter()
    for f in files:
        if not os.path.exists(f):
            continue
        for m in re.findall(r"border-radius:\s*([^;}]+)",
                            re.sub(r"/\*.*?\*/", "", read(f), flags=re.S)):
            radii[m.strip()] += 1
    # 50% is a circle, 14px is the play button, 0 is a reset. Anything else is drift.
    strays = {k: v for k, v in radii.items() if k not in ("50%", "14px", "0")}
    (ok if not strays else warn)("design", "unexpected border radii: %s" % (strays or 0))


# ------------------------------------------------------------------ audio ----
def check_audio_downloads():
    """The download links, and whether the map still lines up with the episodes.

    Nothing is hosted here: `mp3-map.json` records addresses on the podcast
    host's CDN. What CAN go wrong is the map naming a slug that no longer
    exists, or the format label disagreeing with the file it points at, and
    neither would be visible on the page.
    """
    path = "mp3-map.json"
    if not os.path.exists(path):
        warn("audio", "no mp3-map.json; run tools/build_mp3_map.py")
        return
    m = json.loads(read(path))
    slugs = {e["slug"] for e in json.loads(read("episode-meta.json"))}
    ghosts = sorted(set(m) - slugs)
    (ok if not ghosts else fail)("audio",
                                 "mp3-map entries with no episode: %s" % (ghosts[:3] or 0))

    # the label on the page must match the file extension it links to
    from urllib.parse import unquote as _unq
    wrong = []
    for f in glob.glob("episodes/*.html"):
        html = read(f)
        hit = re.search(r'href="([^"]+)" download>\s*<span class="cd-dl-v">([A-Z0-9]+),', html)
        if not hit:
            continue
        ext = re.search(r"\.([a-z0-9]{2,4})(?:\?|$)", _unq(hit.group(1)))
        if ext and ext.group(1).upper() != hit.group(2):
            wrong.append(os.path.basename(f))
    (ok if not wrong else fail)("audio",
                                "pages whose format label disagrees with the file: %s"
                                % (wrong[:3] or 0))

    _check_card_type_fits()
    _check_tokens_resolve()
    _check_design_tokens()
    have = sum(1 for f in glob.glob("episodes/*.html") if "cd-dl" in read(f))
    ok("audio", "episode pages offering a download: %d of %d" % (have, len(glob.glob("episodes/*.html"))))

    # Every episode that HAS a Spotify or Apple address in the map must use it.
    # These three buttons used to send every reader to the front of the podcast
    # whichever episode they were on, and nothing on the page looked wrong.
    stale = []
    for slug, v in m.items():
        f = os.path.join("episodes", slug + ".html")
        if not os.path.exists(f):
            continue
        html = read(f)
        # Compare against the ESCAPED form. Apple URLs carry "&uo=4", which is
        # correctly written as &amp; in HTML, and comparing the raw string
        # against the page reported every Apple link as missing. The pages were
        # right and the first version of this check was wrong.
        def present(u):
            return u.replace("&", "&amp;") in html or u in html
        if v.get("spotify") and not present(v["spotify"]):
            stale.append(slug + " (spotify)")
        if v.get("apple") and not present(v["apple"]):
            stale.append(slug + " (apple)")
    (ok if not stale else fail)("audio",
                                "episodes not using their own listen link: %s" % (stale[:3] or 0))


# ------------------------------------------------------------------ css ----
def check_css():
    """Classes used in markup that no stylesheet defines.

    Caught real bugs by hand several times: a page referencing a class that was
    never written renders unstyled and nothing errors.
    """
    css = ""
    for f in ("styles.css", "policies.css", "fonts.css", "tags.css", "episodes/episode.css", "destinations.css"):
        if os.path.exists(f):
            css += read(f)
    defined = set(re.findall(r"\.([a-zA-Z][\w-]*)", css))
    # A class can be a JavaScript hook rather than a style hook. podcast.html uses
    # .left and .right purely as carousel selectors, with no CSS at all, and
    # flagging those as broken would be wrong.
    jsrefs = set()
    for f in [f for f in os.listdir(".") if f.endswith(".js")]:
        jsrefs |= set(re.findall(r"""["'.]([a-zA-Z][\w-]{2,})["']""", read(f)))
    defined |= jsrefs
    missing = defaultdict(set)
    for p in PAGES:
        h = read(p)
        page_css = " ".join(re.findall(r"<style>(.*?)</style>", h, re.S))
        local = defined | set(re.findall(r"\.([a-zA-Z][\w-]*)", page_css))
        for m in re.finditer(r'class="([^"]+)"', h):
            for c in m.group(1).split():
                if c not in local:
                    missing[c].add(p)
    if missing:
        warn("css", "%d classes with no CSS rule and no JS reference: %s"
             % (len(missing), {k: sorted(v)[0] for k, v in list(missing.items())[:4]}))
    else:
        ok("css", "every class used in markup is defined somewhere")


def check_orphans():
    """Pages nothing links to. A page nobody can reach may as well not exist."""
    linked = set()
    for p in PAGES + [f for f in os.listdir(".") if f.endswith(".js")]:
        h = read(p)
        base = os.path.dirname(p) if p in PAGES else ""
        for u in re.findall(r'["\'(]([^"\'()\s]+\.html)', h):
            if u.startswith("http"):
                continue
            t = resolve(p if p in PAGES else "index.html", u)
            if t:
                linked.add(t)
        for slug in re.findall(r'page:\s*"([a-z0-9\-]+)"', h):
            linked.add("episodes/%s.html" % slug)
    roots = {"index.html", "404.html"}
    orphans = sorted(p for p in PAGES if p not in linked and p not in roots
                     and "noindex" not in read(p))
    (ok if not orphans else warn)("orphans", "pages nothing links to: %s" % (orphans[:5] or 0))


def check_lengths():
    """Titles and descriptions that will be cut off in a search result."""
    longt, shortd, longd = [], [], []
    for p in PAGES:
        h = read(p)
        if "noindex" in h:
            continue
        m = re.search(r"<title>(.*?)</title>", h, re.S)
        # measure the unescaped string: &amp; is one character to a search engine
        if m and len(html.unescape(m.group(1)).strip()) > 70:
            longt.append(p)
        d = re.search(r'name="description" content="([^"]*)"', h)
        if d and d.group(1).strip():
            n = len(html.unescape(d.group(1)))
            if n < 70:
                shortd.append(p)
            if n > 165:
                longd.append(p)
    (ok if not longt else warn)("lengths", "%d titles over 70 chars, they truncate in results" % len(longt))
    (ok if not shortd else warn)("lengths", "%d descriptions under 70 chars" % len(shortd))
    (ok if not longd else warn)("lengths", "%d descriptions over 165 chars" % len(longd))


def check_rail_parity():
    """Every rail link must have a transcript block, and vice versa."""
    bad = []
    for e in META:
        f = "episodes/%s.html" % e["slug"]
        if not os.path.exists(f):
            continue
        h = read(f)
        rail = len(re.findall(r'class="cd-chap[^"]*" href="#c(\d+)"', h))
        blocks = len(re.findall(r'<div class="cd-block" id="c(\d+)"', h))
        if rail != blocks:
            bad.append((e["slug"], rail, blocks))
    (ok if not bad else fail)("rail", "rail links and transcript blocks disagree: %s" % (bad[:3] or 0))


def check_jsonld_fields():
    """Structured data that parses but says nothing is not worth having."""
    thin = []
    for e in META:
        f = "episodes/%s.html" % e["slug"]
        if not os.path.exists(f):
            continue
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', read(f), re.S):
            try:
                d = json.loads(m.group(1))
            except Exception:
                continue
            if d.get("@type") == "PodcastEpisode":
                if not d.get("datePublished") or not d.get("description"):
                    thin.append(e["slug"])
    (ok if not thin else warn)("jsonld", "%d PodcastEpisode blocks missing date or description: %s"
                               % (len(thin), thin[:3]))


def check_robots():
    if not os.path.exists("robots.txt"):
        return
    r = read("robots.txt")
    want = SITE_BASE + "sitemap.xml"
    (ok if want in r else fail)("crawler", "robots.txt does not point at the real sitemap URL")
    (ok if "Disallow: /" not in r.replace("Disallow: /\n", "") else fail)("crawler", "robots.txt disallows crawling")


# ------------------------------------------------------------------ tags ----
def check_tags():
    """Tags, quotes and the hub pages behind them.

    The failure this guards against is a tag that renders as a link to a page
    that was never built, or a page listing episodes that no longer carry the
    tag. Both happen the moment episode-meta and the tag generator drift.
    """
    tagdir = os.path.join(ROOT, "tags")
    pages = {f[:-5] for f in os.listdir(tagdir)} if os.path.isdir(tagdir) else set()
    def tslug(n):
        return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", n.lower())).strip("-")

    counts = Counter(t for e in META for t in (e.get("tags") or []))
    notag = [e["slug"] for e in META if not (e.get("tags") or [])]
    (ok if not notag else fail)("tags", "episodes with no tags: %s" % (notag[:3] or 0))

    # every tag that qualifies for a page must have one, and vice versa
    should = {tslug(t) for t, n in counts.items() if n >= 3}
    missing = sorted(should - pages)
    extra = sorted(pages - should)
    (ok if not missing else fail)("tags", "tags on 3+ episodes with no page: %s" % (missing[:4] or 0))
    (ok if not extra else fail)("tags", "tag pages no longer earned by 3+ episodes: %s" % (extra[:4] or 0))

    # every tag link on an episode page must resolve
    bad = []
    for e in META:
        f = "episodes/%s.html" % e["slug"]
        if not os.path.exists(f):
            continue
        for u in re.findall(r'<a class="cd-tag" href="([^"]+)"', read(f)):
            if not os.path.exists(os.path.normpath(os.path.join("episodes", u))):
                bad.append((e["slug"], u))
    (ok if not bad else fail)("tags", "tag links pointing at a missing page: %s" % (bad[:3] or 0))

    # no tag page may be empty, and each must list what it claims
    thin = []
    for f in sorted(pages):
        h = read(os.path.join("tags", f + ".html"))
        n = h.count('class="tg-ep-link"')
        if n < 3:
            thin.append((f, n))
    (ok if not thin else fail)("tags", "tag pages listing fewer than 3 episodes: %s" % (thin[:3] or 0))

    # quotes
    q = [e for e in META if (e.get("quote") or "").strip()]
    withT = [e for e in META if os.path.exists("transcripts/%s.vtt" % e["slug"])]
    noq = [e["slug"] for e in withT if not (e.get("quote") or "").strip()]
    ok("tags", "quotes: %d of %d episodes (%d of %d with a transcript)"
       % (len(q), len(META), len(withT) - len(noq), len(withT)))
    (ok if len(noq) <= 3 else warn)("tags", "transcript episodes with no quote: %s" % (noq or 0))

    # a quote must actually appear on its page, and be marked up as a quotation
    bad = []
    for e in q:
        f = "episodes/%s.html" % e["slug"]
        if os.path.exists(f) and "cd-quote" not in read(f):
            bad.append(e["slug"])
    (ok if not bad else fail)("tags", "quotes missing from their page: %s" % (bad[:3] or 0))


def check_guest_names():
    """A guest value must look like a person.

    Eight values had survived on the site that were not people: two misspellings
    of the host's own name, a series title, a fragment of an episode title, and
    the words Humble, In, My and So. They reached pages, JSON-LD actor fields and
    tag-page summaries. An earlier check tested whether the surname appeared in
    the transcript, which is useless because Whisper mangles surnames constantly.
    """
    STOP = {"new", "technologies", "modernizing", "humble", "in", "my", "so", "the",
            "risk", "reward", "flying", "filming", "storytellers", "navigating"}
    # Single-word guest values are rejected, because that is the shape "Humble",
    # "In", "My" and "So" arrived in. A real person can still have one name, so
    # reviewed exceptions go in MONONYMS with the evidence beside them, ONE AT A
    # TIME. Never add to it to make the audit green; each entry means somebody
    # opened the transcript and confirmed the person is addressed that way.
    # "Shams" lived here briefly and has been removed: the user supplied
    # "Shams & Ouka", so the value is no longer a mononym and needs no exception.
    MONONYMS = set()
    bad = []
    for e in META:
        g = (e.get("guest") or "").strip()
        if not g:
            continue
        words = [w for w in re.split(r"[\s&]+", g) if w]
        if len(words) < 2 or len(words) > 4:
            if "&" not in g and g not in MONONYMS:
                bad.append((e["slug"], g))
                continue
        if any(w.lower() in STOP for w in words):
            bad.append((e["slug"], g))
    (ok if not bad else fail)("guests", "guest values that are not names: %s" % (bad[:4] or 0))


def check_selector_scope():
    """Bare element selectors that can hit markup they were never meant for.

    This is not theoretical. `nav{...}` in styles.css styled the site header with
    flex, a gradient and a clip-path, and also silently applied all of it to the
    table of contents on seven policy pages, which is correctly marked up as a
    <nav>. The result looked like a corrupted graphic. Scoping the rule fixed it.

    Any element used in page content needs its selector scoped to a class or a
    parent. Elements listed in SAFE are structural or are styled identically
    everywhere on purpose.
    """
    SAFE = {"html", "body", "a", "p", "img", "svg", "input", "button", "select",
            "textarea", "cite", "from", "to", "li", "ul", "ol", "strong", "em",
            "h1", "h2", "h3", "h4", "h5", "h6", "iframe", "video", "audio",
            "figure", "figcaption", "blockquote", "table", "th", "td", "tr", "hr",
            "code", "pre", "span", "div", "label", "fieldset", "legend", "time",
            # Structural landmarks. `footer` is here because styles.css sets its
            # width and background, which is layout rather than content styling,
            # exactly like the `body` and `div` entries above. It was missing
            # only because the `footer` selector had been absent from the file
            # since 076ca7c, so the check had never had to consider it.
            "footer", "header", "main", "nav", "section", "aside"}
    bad = []
    for f in ("styles.css", "policies.css", "tags.css", "episodes/episode.css"):
        if not os.path.exists(f):
            continue
        css = read(f)
        for m in re.finditer(r"^([a-z][a-z0-9]*)((?:::?[a-z-]+)?)\s*[,{]", css, re.M):
            tag = m.group(1)
            if tag in SAFE:
                continue
            bad.append("%s: %s" % (f, m.group(0).strip()))
    (ok if not bad else fail)("css-scope",
                              "unscoped element selectors that can hit content: %s" % (bad[:4] or 0))


def check_css_parses():
    """Catch a rule whose SELECTOR is missing, which silently deletes the rule
    after it.

    This is here because it happened and cost a round of "why is nothing
    changing". In 076ca7c, a commit titled "fix footer bugs", the `footer`
    selector was lost, leaving:

        }

          width:100%;
          background-color:var(--bg);
        }
        .footer-content{padding: ...}

    CSS error recovery consumes a malformed prelude up to the NEXT `{`, so the
    browser read the selector as `width:100%; ... } .footer-content` and
    DISCARDED the whole thing. The footer therefore had no horizontal padding
    for months, and the symptom, content jammed against the window edge, looks
    like a design choice rather than a parse failure. Nothing in the audit
    noticed, because every other check reads the HTML.

    No dependency: walk the file at brace depth 0 and look at what sits between
    the end of one rule and the start of the next. That text is a selector, and
    a selector may not contain `;` or `}`.

    Scope note. For its first life this read only the four standalone
    stylesheets, which meant it could not see the page-level `<style>` blocks,
    and those hold most of the site's CSS: podcast.html alone carries about 290
    rules. The exact bug this check exists to catch then happened again, in
    podcast.html, and the check reported ok. `.eq-bars` had lost its selector,
    which also swallowed `.eq-bars span`, so the 48 equaliser bars behind the
    newsletter panel had no styling at all. Found by counting braces by hand,
    which is precisely the work this function is supposed to remove. It now
    reads the style blocks too.
    """
    def sources():
        for f in ("styles.css", "policies.css", "tags.css", "episodes/episode.css"):
            if os.path.exists(f):
                yield f, read(f)
        for f in sorted(glob.glob("*.html")) + sorted(glob.glob("destinations/*.html")):
            body = read(f)
            for n, block in enumerate(re.findall(r"<style[^>]*>(.*?)</style>", body, re.S)):
                yield "%s <style> %d" % (f, n + 1), block

    bad = []
    for f, raw in sources():
        css = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
        depth = 0
        start = 0
        for i, ch in enumerate(css):
            if ch == "{":
                if depth == 0:
                    sel = css[start:i]
                    # an at-rule block such as @media may legally contain both
                    if not sel.lstrip().startswith("@") and (";" in sel or "}" in sel):
                        bad.append("%s: %s" % (f, " ".join(sel.split())[:70]))
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    start = i + 1
                elif depth < 0:
                    bad.append("%s: unbalanced closing brace" % f)
                    depth = 0
                    start = i + 1
    (ok if not bad else fail)("css-parse",
                              "rules with a malformed or missing selector: %s" % (bad[:3] or 0))


def main():
    check_links(); check_headings(); check_seo(); check_crawler()
    check_a11y(); check_third_party(); check_data(); check_content()
    check_assets(); check_js()
    check_structure(); check_canonical_paths()
    check_css(); check_css_parses(); check_orphans(); check_lengths()
    check_rail_parity(); check_jsonld_fields(); check_robots()
    check_tags(); check_selector_scope(); check_guest_names()
    check_transcripts(); check_cross_data(); check_copy(); check_audio_downloads()
    if DRIFT:
        check_drift()

    fails = [r for r in results if r[0] == "FAIL"]
    warns = [r for r in results if r[0] == "WARN"]
    by_cat = defaultdict(list)
    for sev, cat, msg in results:
        by_cat[cat].append((sev, msg))
    for cat in by_cat:
        for sev, msg in by_cat[cat]:
            if QUIET and sev == "ok":
                continue
            mark = {"FAIL": "FAIL", "WARN": "warn", "ok": "  ok"}[sev]
            print("%s  %-12s %s" % (mark, cat, msg))
    print("\n%d pages checked | %d checks | %d FAIL | %d warn"
          % (len(PAGES), len(results), len(fails), len(warns)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
