#!/usr/bin/env python3
"""
Breakers (owner, 29 Oct 2026, style A of three mock-ups): one big photograph, edge to edge, between two sections of
a long page, fading into the page black at top and bottom, with one short line and the place. A rest for the eye
and a feel for the place before the next block of words; once a page, on the long pages only (home, Kenya, India),
from the owner's own photographs. The look is in src/v2.css (BREAKERS). Written between <!--v4br--> marks just
before the section named, so a second run writes the same bytes. Run by tools/v4_build.py after tools/v4_footer.py.
Each has a Share button (audit 22 Dec 2026, 1.15) in the corner opposite its line.

    python3 tools/v4_breakers.py
"""
import hashlib
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
MARK = ("<!--v4br-->", "<!--/v4br-->")
# page, the section it stands before, the photograph (from the repo root, without extension), its size, alt, line, place,
# and the point of the photograph that stays in a narrow crop (the wing)
BREAKERS = [
    ("index.html", "listen", "assets/images/himalayas-1", 1600, 1200, "Paraglider over snow-capped Himalayan peaks", "Touch The Sky With Glory", "Himalaya", "30% 35%"),
    ("destinations/kenya.html", "dates", "assets/destinations/kenya/gallery/kerio-valley", 1152, 768, "Paragliders over the green slopes of the Kerio Valley", "Six Sites Down The Rift", "Kerio Valley, Kenya", "70% 50%"),
    ("destinations/india.html", "dates", "assets/destinations/india/gallery/front-range", 1400, 933, "A pilot flying along the forested front range, snow peaks behind", "Along The Front Range", "Dhauladhar, India", "22% 45%"),
]


def block(rel, src, w, h, alt, line, place, focus, page=""):
    """The breaker, with its Share button (the owner's rule: every photo has one; audit 1.15) in the corner opposite
    its line. A photograph the page already shows in its gallery (page#photo-<name>, tools/v4_ux.py) shares that
    frame; any other takes the id itself, so page#photo-<name> opens on it."""
    up = "../" * (rel.count("/") + 2)
    pid = "photo-" + os.path.basename(src)
    own = ' id="%s"' % pid if ('id="%s"' % pid) not in page else ""
    # its title is the breaker's own line (data-t, read by v4-share.js), so no new words for the translations
    share = '<button type="button" class="v4br-share" data-share data-share-url="#%s"></button>' % pid
    # smaller copies where they are made (<photo>-640 and -1280, audit 3.10: the home's Himalaya): the picture fills the
    # screen's width and the band's height (80vh, 70vh on a phone) by cover, so it is drawn at the larger of the two
    sizes = ""
    sets = {}
    for ext in ("webp", "jpg"):
        cand = [("%s%s-%d.%s" % (up, src, k, ext), k) for k in (640, 1280)
                if os.path.exists(os.path.join(ROOT, "%s-%d.%s" % (src, k, ext)))]
        sets[ext] = ", ".join(["%s %dw" % c for c in cand] + ["%s%s.%s %dw" % (up, src, ext, w)]) if cand else ""
    if sets["webp"]:
        r = w / h
        sizes = ' sizes="(max-width:760px) max(100vw, %.1fvh), max(100vw, %.1fvh)"' % (70 * r, 80 * r)
    # the photograph waits (data-v4-src, src/v4-ux-media.js) until the band is about 600px from the screen: a lazy
    # image still came with the page's first screen on a laptop (the browser fetches lazy pictures up to 1250px
    # away); without script the <noscript> copy shows
    webp_set = sets["webp"] or "%s%s.webp" % (up, src)
    source = '<source data-v4-srcset="%s"%s type="image/webp">' % (webp_set, sizes)
    img_set = ' data-v4-srcset="%s"%s' % (sets["jpg"], sizes) if sets["jpg"] else ""
    still = '<img src="%s%s.jpg" width="%d" height="%d" alt="%s" decoding="async" style="object-position:%s">' % (up, src, w, h, alt, focus)
    return ('%s<div class="v4br" data-share-box%s><picture>%s'
            '<img data-v4-src="%s%s.jpg"%s width="%d" height="%d" alt="%s" decoding="async" style="object-position:%s"></picture>'
            '<noscript>%s</noscript><p class="v4br-l" data-t>%s</p><span class="v4br-p">%s</span>%s</div>%s\n'
            % (MARK[0], own, source, up, src, img_set, w, h, alt, focus, still, line, place, share, MARK[1]))


SHARE_MARK = ("<!--v4u-share-->", "<!--/v4u-share-->")


def share_head(rel, src):
    """v4-share.css and v4-share.js in the head, between tools/v4_ux.py's own marks (the same block, the same place)."""
    if SHARE_MARK[0] in src:
        return src
    up = "../" * rel.count("/")
    ver = lambda n: hashlib.md5(open(os.path.join(V4, n), "rb").read()).hexdigest()[:8]
    head = ('<link rel="stylesheet" href="%sv4-share.css?v=%s"><script defer src="%sv4-share.js?v=%s"></script>'
            % (up, ver("v4-share.css"), up, ver("v4-share.js")))
    k = src.index("</head>")
    return src[:k] + SHARE_MARK[0] + head + SHARE_MARK[1] + "\n" + src[k:]


def main():
    for rel, before, src, w, h, alt, line, place, focus in BREAKERS:
        for ext in (".webp", ".jpg"):
            if not os.path.exists(os.path.join(ROOT, src + ext)):
                raise SystemExit("v4_breakers: missing " + src + ext)
        path = os.path.join(V4, rel)
        s = open(path, encoding="utf-8").read()
        s = re.sub(re.escape(MARK[0]) + ".*?" + re.escape(MARK[1]) + r"\n", "", s, flags=re.S)
        m = re.search(r'<section[^>]*\sid="%s"' % before, s)
        if not m:
            raise SystemExit("v4_breakers: %s has no #%s" % (rel, before))
        out = s[:m.start()] + block(rel, src, w, h, alt, line, place, focus, s) + s[m.start():]
        # the Share button's script and styles, as the other shared photographs have them (tools/v4_ux.py)
        out = share_head(rel, out)
        if out != open(path, encoding="utf-8").read():
            open(path, "w", encoding="utf-8").write(out)
    print("v4 breakers: %d pages" % len(BREAKERS))


if __name__ == "__main__":
    main()
