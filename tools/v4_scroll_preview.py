#!/usr/bin/env python3
"""Scroll feel: the home page with the new scroll, packed as one claude.ai preview (chat 35, 17 Dec 2026).

The live home is not touched. This reads prototypes/v4/index.html (as the build wrote it), marks what reveals
(text .rv, headings .rv-line, photos .rv-img with .rv-zoom inside, count-ups data-count, a --d stagger), adds
lenis (lib/lenis.min.js), src/v4-scroll.css and src/v4-scroll.js, and packs it into OUT_DIR with every file it
uses beside it under flat names (an artifact can load nothing from other hosts, so YouTube stills are fetched).
Links to other site pages point at paraglidingatlas.com. Only below the opening is marked: the opening keeps
its own motion.

    python3 tools/v4_scroll_preview.py OUT_DIR
"""
import hashlib
import os
import re
import shutil
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
done = {}


def add_class(tag, cls, extra=""):
    """<div class="a"> -> <div class="a cls" extra>"""
    if 'class="' in tag:
        tag = re.sub(r'class="([^"]*)"', lambda m: 'class="%s %s"' % (m.group(1), cls), tag, count=1)
    else:
        tag = tag[:-1] + ' class="%s">' % cls
    if extra:
        tag = tag[:-1] + " " + extra + ">"
    return tag


def mark(h):
    start = h.index('<section id="destinations"')
    head, body = h[:start], h[start:]
    end = body.index("</footer>")
    body, tail = body[:end], body[end:]
    sub = lambda pat, cls, b, n=0: re.sub(pat, lambda m: add_class(m.group(0), cls), b, count=n)
    body = sub(r'<(?:span|p) class="kit-(?:kicker|intro|note)"[^>]*>', "rv", body)
    # the booking call already arrives on its own (is-armed / is-in): left as it is
    body = body.replace('<div class="v4-call-copy"> <span class="kit-kicker rv">', '<div class="v4-call-copy"> <span class="kit-kicker">')
    body = re.sub(r'(<div class="v4-call-copy">\s*<span class="kit-kicker) rv">', r'\1">', body)
    body = sub(r'<h2 class="kit-title"[^>]*>', "rv-line", body)
    body = sub(r'<div class="ep-search-section v2-search"[^>]*>', "rv", body)
    body = sub(r'<label class="v2-search-label" for="newsletterEmail">', "rv", body)
    body = sub(r'<div class="v2-nl-row">', "rv", body)
    body = sub(r'<p class="fine-print">', "rv", body)
    body = sub(r'<div class="nx-cards">', "rv-img", body)
    body = sub(r'<ul class="nx-key"[^>]*>', "rv", body)
    # the podcast: the lead's still wipes in, its words follow; the other episodes rise one after another
    body = sub(r'<div class="lb-frame">', "rv-img", body)
    body = re.sub(r'<a class="lb-pic"', '<a class="lb-pic rv-zoom"', body)
    body = sub(r'<div class="lb-txt">', "rv", body)
    body = body.replace('<div class="lb-txt rv">', '<div class="lb-txt rv" style="--d:2">')
    body = sub(r'<div class="lb-ctl">', "rv", body)
    body = body.replace('<div class="lb-ctl rv">', '<div class="lb-ctl rv" style="--d:3">')
    body = sub(r'<div class="lb-globe"[^>]*>', "rv", body)
    k = iter(range(1000))
    body = re.sub(r'<details class="kit-panel v4-why-item">',
                  lambda m: '<details class="kit-panel v4-why-item rv" style="--d:%d">' % next(k), body)
    body = body.replace("<b data-days>", "<b data-days data-count>")
    return head + body + tail


def mark_footer(h):
    i = h.index("<footer")
    j = h.index("</footer>", i)
    f = h[i:j]
    k = iter(range(100))
    f = re.sub(r'<div class="footer-col( footer-brand)?">',
               lambda m: '<div class="footer-col%s rv" style="--d:%d">' % (m.group(1) or "", next(k)), f)
    return h[:i] + f + h[j:]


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
    full = os.path.normpath(os.path.join(V4, path))
    if path.endswith(".html") or os.path.isdir(full):
        rel = os.path.relpath(full, V4) if full.startswith(V4) else os.path.relpath(full, ROOT)
        rel = re.sub(r"(^|/)index\.html$", r"\1", rel)
        rel = re.sub(r"\.html$", "", rel)
        return "https://paraglidingatlas.com/" + rel + ("?" + rest if rest else "") + ("#" + frag if frag else "")
    if os.path.exists(full):
        return flat(full)
    print("missing", u)
    return u


h = open(os.path.join(V4, "index.html")).read()
h = mark_footer(mark(h))
h = re.sub(r'<script defer src="pwa\.js[^"]*"></script>', "", h)
h = re.sub(r'<link rel="manifest"[^>]*>', "", h)
h = h.replace("</head>", '<link rel="stylesheet" href="src/v4-scroll.css">\n</head>', 1)
h = h.replace("</body>", '<script src="lib/lenis.min.js"></script>\n<script src="src/v4-scroll.js"></script>\n</body>', 1)
h = re.sub(r'\b(src|href|action|data-full|data-ep|data-still|poster)="([^"]*)"', lambda m: '%s="%s"' % (m.group(1), fix(m.group(2))), h)
h = re.sub(r'\bsrcset="([^"]*)"', lambda m: 'srcset="%s"' % ", ".join(
    " ".join([fix(x.split()[0])] + x.split()[1:]) for x in m.group(1).split(",") if x.strip()), h)
h = re.sub(r"<title>[^<]*</title>", '<title>Scroll feel preview</title>\n<meta name="claude:search" content="A preview of the Paragliding Atlas home page with a slower, smoother scroll: soft reveals of text, headings and photos, and a thin orange progress line at the top. Scroll through it on a laptop or phone to judge the feel.">', h, count=1)
open(os.path.join(OUT, "index.html"), "w").write(h)
# the opening's script builds its own picture paths (img/opening/...): that folder goes in as it is
shutil.copytree(os.path.join(V4, "img", "opening"), os.path.join(OUT, "img", "opening"), dirs_exist_ok=True)
files = [os.path.join(dp, f) for dp, _, fs in os.walk(OUT) for f in fs]
print(len(files), "files in", OUT, sum(os.path.getsize(f) for f in files) // 1024, "KB")
