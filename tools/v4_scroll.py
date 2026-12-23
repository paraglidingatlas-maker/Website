#!/usr/bin/env python3
"""SWITCHED OFF 22 Dec 2026 (owner: "the scroll is glitchy, revert it"); no longer a build step. Kept for a
later try. The scroll feel on the home page (owner's yes, 20 Dec 2026, chat 36; built as a preview in chat 35).

Marks what reveals below the hero on prototypes/v4/index.html (text .rv, headings .rv-line, photos .rv-img with
.rv-zoom inside, count-ups data-count, a --d stagger) and links v4-scroll.css (head) and lib/lenis.min.js +
v4-scroll.js (end of body, deferred). The served v4-scroll.css/js are written by tools/v4_min.py from
src/v4-scroll.css/js, which say what moves and why. The hero keeps the browser's own scroll. Idempotent: a page
that already links v4-scroll.js is left as it is. A build step of tools/v4_build.py, after the last page pass.

    python3 tools/v4_scroll.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
PAGES = ["index.html"]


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


def install(h):
    if 'v4-scroll.js' in h:
        return h
    h = mark_footer(mark(h))
    h = h.replace("</head>", '<link rel="stylesheet" href="v4-scroll.css">\n</head>', 1)
    h = h.replace("</body>", '<script defer src="lib/lenis.min.js"></script>\n<script defer src="v4-scroll.js"></script>\n</body>', 1)
    return h


def main():
    for rel in PAGES:
        p = os.path.join(V4, rel)
        h = open(p, encoding="utf-8").read()
        out = install(h)
        if out != h:
            open(p, "w", encoding="utf-8").write(out)
            print("v4 scroll: %s marked" % rel)
        else:
            print("v4 scroll: %s already has it" % rel)


if __name__ == "__main__":
    main()
