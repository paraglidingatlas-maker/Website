#!/usr/bin/env python3
"""Page preview (chat 39, 26 Dec 2026, from tools/v4_air_preview.py): one v4 page with preview-only effects
switched on, packed as a claude.ai preview: --air <material> (src/v4-air.js + .css on the opening), --brackets
(src/v4-brackets.js, the moving corners), --switch (a small "Draw / Glide" switch for the corners). The live page is not touched. It reads the built page, puts
data-air="<material>" on its opening (header) and the script at the end of the body, and packs every file it
uses beside it under flat names, as tools/v4_scroll_preview.py does. Links to other site pages point at
paraglidingatlas.com.

    python3 tools/v4_page_preview.py index.html OUT_DIR --brackets --switch
    python3 tools/v4_page_preview.py knowledge-base/meteorology.html OUT_DIR --air isobars --brackets
"""
import hashlib
import os
import re
import shutil
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
import argparse
ap = argparse.ArgumentParser()
ap.add_argument("page"); ap.add_argument("out")
ap.add_argument("--air", default="")
ap.add_argument("--brackets", action="store_true")
ap.add_argument("--switch", action="store_true")
AG = ap.parse_args()
PAGE, MATERIAL, OUT = AG.page, AG.air, AG.out
BASE = os.path.dirname(os.path.join(V4, PAGE))
os.makedirs(OUT, exist_ok=True)
done = {}


def flat(path):
    path = os.path.normpath(path)
    if path in done:
        return done[path]
    base = os.path.basename(path)
    name = base if base not in done.values() else hashlib.md5(path.encode()).hexdigest()[:6] + "-" + base
    done[path] = name
    if path.endswith(".css"):
        css = open(path).read()
        d = os.path.dirname(path)
        css = re.sub(r'url\((["\']?)(?!data:|https?:|#)([^)"\'?#]+)([^)"\']*)\1\)',
                     lambda m: "url(%s%s%s)" % (m.group(1), flat(os.path.join(d, m.group(2))) if os.path.exists(os.path.join(d, m.group(2))) else m.group(2), m.group(1)), css)
        open(os.path.join(OUT, name), "w").write(css)
    else:
        shutil.copy(path, os.path.join(OUT, name))
    return name


def yt(url):
    name = "yt-" + url.split("/vi/")[1].replace("/", "-")
    p = os.path.join(OUT, name)
    if not os.path.exists(p):
        try:
            with urllib.request.urlopen(url) as r:
                open(p, "wb").write(r.read())
        except Exception:
            alt = url.replace("maxresdefault", "hqdefault")
            with urllib.request.urlopen(alt) as r:
                open(p, "wb").write(r.read())
    return name


def fix(u):
    if u.startswith("https://i.ytimg.com/"):
        return yt(u)
    if u.startswith(("http:", "https:", "#", "mailto:", "tel:", "data:", "javascript:")) or not u:
        return u
    path, _, rest = u.partition("?")
    path, _, frag = path.partition("#")
    if path == "index.html":
        return "index.html" + ("#" + frag if frag else "")
    full = os.path.normpath(os.path.join(BASE, path))
    if path.endswith(".html") or os.path.isdir(full):
        rel = os.path.relpath(full, V4) if full.startswith(V4) else os.path.relpath(full, ROOT)
        rel = re.sub(r"(^|/)index\.html$", r"\1", rel)
        rel = re.sub(r"\.html$", "", rel)
        return "https://paraglidingatlas.com/" + rel + ("?" + rest if rest else "") + ("#" + frag if frag else "")
    if os.path.exists(full):
        return flat(full)
    print("missing", u)
    return u


h = open(os.path.join(V4, PAGE), encoding="utf-8").read()
h = re.sub(r'<script defer src="[^"]*pwa\.js[^"]*"></script>', "", h)
h = re.sub(r'<link rel="manifest"[^>]*>', "", h)
rel = lambda f: os.path.relpath(os.path.join(V4, "src", f), BASE)
if MATERIAL:
    h = h.replace('<header class="k-hero"', '<header class="k-hero" data-air="%s"' % MATERIAL, 1)
    h = h.replace("</head>", '<link rel="stylesheet" href="%s">\n</head>' % rel("v4-air.css"), 1)
    h = h.replace("</body>", '<script src="%s"></script>\n</body>' % rel("v4-air.js"), 1)
if AG.brackets:
    h = h.replace("</head>", '<script>if(/glide/.test(location.hash))document.documentElement.setAttribute("data-br","glide")</script>\n</head>', 1)
    h = h.replace("</body>", '<script src="%s"></script>\n</body>' % rel("v4-brackets.js"), 1)
if AG.switch:
    h = h.replace("</body>", """<div style="position:fixed;left:12px;bottom:12px;z-index:2147483001;display:flex;gap:4px;align-items:center;padding:4px;border-radius:8px;background:rgba(20,21,25,.92);border:1px solid rgba(255,255,255,.14);font:500 12px/1 'DM Mono',monospace;color:#cfcdd2">
<span style="padding:0 6px">Corners (preview)</span>
<button type="button" onclick="location.hash='draw';location.reload()" style="font:inherit;padding:7px 10px;border-radius:6px;border:0;cursor:pointer" id="brs-d">Draw</button>
<button type="button" onclick="location.hash='glide';location.reload()" style="font:inherit;padding:7px 10px;border-radius:6px;border:0;cursor:pointer" id="brs-g">Glide</button>
<script>(function(){var g=/glide/.test(location.hash),on="background:#ff7517;color:#141519",off="background:#2a2b31;color:#cfcdd2";document.getElementById("brs-d").style.cssText+=g?off:on;document.getElementById("brs-g").style.cssText+=g?on:off;history.scrollRestoration="manual";scrollTo(0,0)})()</script></div>
</body>""", 1)
h = re.sub(r'\b(src|href|action|data-full|data-ep|data-still|poster)="([^"]*)"', lambda m: '%s="%s"' % (m.group(1), fix(m.group(2))), h)
h = re.sub(r'\bsrcset="([^"]*)"', lambda m: 'srcset="%s"' % ", ".join(
    " ".join([fix(x.split()[0])] + x.split()[1:]) for x in m.group(1).split(",") if x.strip()), h)
h = re.sub(r"<title>[^<]*</title>", '<title>Preview</title>', h, count=1)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(h)
files = [os.path.join(dp, f) for dp, _, fs in os.walk(OUT) for f in fs]
print(len(files), "files in", OUT, sum(os.path.getsize(f) for f in files) // 1024, "KB")
