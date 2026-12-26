#!/usr/bin/env python3
"""Air preview: one v4 page with the drifting "material in the air" (src/v4-air.js) switched on, packed as a
claude.ai preview (chat 36, 22 Dec 2026). The live page is not touched. It reads the built page, puts
data-air="<material>" on its opening (header) and the script at the end of the body, and packs every file it
uses beside it under flat names, as tools/v4_scroll_preview.py does. Links to other site pages point at
paraglidingatlas.com.

    python3 tools/v4_air_preview.py knowledge-base/meteorology.html isobars OUT_DIR
"""
import hashlib
import os
import re
import shutil
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
PAGE, MATERIAL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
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
h = h.replace('<header class="k-hero"', '<header class="k-hero" data-air="%s"' % MATERIAL, 1)
h = h.replace("</head>", '<link rel="stylesheet" href="%s">\n</head>' % os.path.relpath(os.path.join(V4, "src", "v4-air.css"), BASE), 1)
h = h.replace("</body>", '<script src="%s"></script>\n</body>' % os.path.relpath(os.path.join(V4, "src", "v4-air.js"), BASE), 1)
h = re.sub(r'\b(src|href|action|data-full|data-ep|data-still|poster)="([^"]*)"', lambda m: '%s="%s"' % (m.group(1), fix(m.group(2))), h)
h = re.sub(r'\bsrcset="([^"]*)"', lambda m: 'srcset="%s"' % ", ".join(
    " ".join([fix(x.split()[0])] + x.split()[1:]) for x in m.group(1).split(",") if x.strip()), h)
h = re.sub(r"<title>[^<]*</title>", '<title>Air preview</title>', h, count=1)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(h)
files = [os.path.join(dp, f) for dp, _, fs in os.walk(OUT) for f in fs]
print(len(files), "files in", OUT, sum(os.path.getsize(f) for f in files) // 1024, "KB")
