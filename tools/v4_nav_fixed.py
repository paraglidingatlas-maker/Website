#!/usr/bin/env python3
"""
A header that never jumps (audit 22 Dec 2026, 1.17): what used to arrive late in the header is now in it
from the start.

  - Search: written into every header, between <!-- v4:search --> marks, just before the button slot (Enquire
    Now). It used to be put there by src/v2-immersive.js about half a second after the page arrived, and every
    link jumped 134 px to the left when it came. The script now finds this button and gives it its click (it
    still makes one on a page this pass has not reached). Its words are the menu's own, "Search", with the same
    word as its name for when the label is hidden (at 1320 px and below the button is the glass alone).
  - Enquire's own page keeps the button slot, with "Book a Call" (the owner's calendar, as in the footer) in
    place of "Enquire Now", which would only reload the page. The slot used to be emptied there
    (src/v4-ux.css), so Enquire's header was laid out unlike every other.

The header's columns themselves (the name, the links from one place on every page, the buttons) are in
src/v2.css ("A HEADER THAT NEVER JUMPS"), so a button that comes or goes can no longer move the links.

Same marks idea as tools/v4_nav_record.py and tools/v4_nav_live.py; a second run writes the same bytes. It runs
in tools/v4_build.py after v4_nav_live; owned pages (record-*, expeditions*, media*, srs-*) keep what a hand run
wrote, so run this by hand after their generators and commit them (their generators take the header from
partners.html or about.html, which this pass reaches in the build). The samples (the owner's option pages) are
left as they are.

The translated pages (tools/v4_i18n.py) are made from the English pages after this, in the build, so this leaves
them alone: "Search" and "Book a Call" are segments with their translations already in
tools/data/i18n/<lang>.json (checked: every language still publishes the home and Enquire).

    python3 tools/v4_nav_fixed.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
CALL = "https://calendar.app.google/HaJMYuiomt5Db9eh8"
OPEN, CLOSE = "<!-- v4:search -->", "<!-- /v4:search -->"
SEARCH = ('<button type="button" class="v4-open" aria-expanded="false" aria-label="Search"><svg viewBox="0 0 24 24" fill="none" '
          'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/>'
          '<path d="M20 20l-4.2-4.2"/></svg><span>Search</span></button>')
NAV = re.compile(r"<nav>\s*<span class=\"nav-corner-l\"></span>.*?</nav>", re.S)
MINE = re.compile(r"[ \t]*" + re.escape(OPEN) + r".*?" + re.escape(CLOSE) + r"\n?", re.S)
CTA = re.compile(r'([ \t]*)<a href="[^"]*" class="nav-cta"[^>]*>.*?</a>', re.S)
ENQ_CTA = ('<a href="%s" class="nav-cta" target="_blank" rel="noopener" data-hover><span>Book a Call</span></a>' % CALL)
# the translated pages are made from the English pages by tools/v4_i18n.py, after this in the build
LANG_DIRS = [v["dir"] for v in json.load(open(os.path.join(ROOT, "tools", "data", "i18n", "config.json"), encoding="utf-8"))["langs"].values()]


def header(rel, nav):
    nav = MINE.sub("", nav)
    m = CTA.search(nav)
    if not m:
        return nav
    cta = m.group(0)[len(m.group(1)):]
    if rel == "enquire.html":
        cta = ENQ_CTA
    return nav[:m.start()] + m.group(1) + OPEN + SEARCH + CLOSE + "\n" + m.group(1) + cta + nav[m.end():]


def main():
    n = 0
    for d, dirs, fs in os.walk(V4):
        dirs[:] = [x for x in dirs if x not in ("src", "samples") and not (d == V4 and x in LANG_DIRS)]
        for f in fs:
            if not f.endswith(".html"):
                continue
            p = os.path.join(d, f)
            rel = os.path.relpath(p, V4).replace(os.sep, "/")
            src = open(p, encoding="utf-8").read()
            m = NAV.search(src)
            if not m:
                continue
            out = src[:m.start()] + header(rel, m.group(0)) + src[m.end():]
            if out != src:
                with open(p, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(out)
            n += 1
    print("v4_nav_fixed: Search in the header of %d pages" % n)


if __name__ == "__main__":
    main()
