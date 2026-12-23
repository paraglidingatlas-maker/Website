#!/usr/bin/env python3
"""
A number and its unit never part at a line's end (audit 22 Dec 2026, 2.12): a no-break space between a number
and the unit of measure after it ("600&nbsp;metres", "40&nbsp;km/h", "48&nbsp;hours"), in a page's running text.

What it touches: text between tags only, never an attribute, a script, a style, an SVG, code or pre; only the
space between a number and a unit of measure (UNITS: km/h, m/s, km, m, cm, mm, kg, h, min, s, and the same
spelled out, singular or plural), so "6 places" or "100 pilots" are left to their boxes' own rules. A second run
writes the same bytes.

Where it runs: tools/v4_build.py, after the knowledge base passes, on the knowledge base's topic pages
(knowledge-base/*.html, the hub aside): they are English only, so no translation is touched. The other pages
take the no-break space in their own sources (the trip pages, the record page) where a line was seen to part.
The translated pages keep the spaces their translations have: the translation build (tools/v4_i18n.py) writes a
translation's own text around its numbers, so a no-break space there is that build's to add.

    python3 tools/v4_nbsp.py [PAGE ...]      # pages relative to prototypes/v4; none: the topic pages
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
UNITS = ("km/h", "m/s", "km", "m", "cm", "mm", "kg", "h", "min", "s",
         "metre", "metres", "kilometre", "kilometres", "centimetre", "centimetres", "millimetre", "millimetres",
         "hour", "hours", "minute", "minutes", "second", "seconds")
NUM_UNIT = re.compile(r"(?<![\w.,/])(\d+(?:[.,]\d+)*) (%s)(?![\w/])" % "|".join(sorted(map(re.escape, UNITS), key=len, reverse=True)))
SKIP = re.compile(r"<(script|style|svg|code|pre|textarea|template)\b.*?</\1\s*>|<!--.*?-->|<[^>]+>", re.S | re.I)


def nbsp_units(src):
    """the page with a no-break space between each number and its unit, in its text only"""
    out, pos = [], 0
    for m in SKIP.finditer(src):
        out.append(NUM_UNIT.sub(r"\1&nbsp;\2", src[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(NUM_UNIT.sub(r"\1&nbsp;\2", src[pos:]))
    return "".join(out)


def topic_pages():
    return sorted(os.path.relpath(p, V4) for p in glob.glob(os.path.join(V4, "knowledge-base", "*.html")))


def main(pages):
    n = 0
    for rel in pages:
        path = os.path.join(V4, rel)
        src = open(path, encoding="utf-8").read()
        new = nbsp_units(src)
        if new != src:
            open(path, "w", encoding="utf-8").write(new)
            n += 1
    print("v4_nbsp: %d of %d pages changed" % (n, len(pages)))


if __name__ == "__main__":
    main(sys.argv[1:] or topic_pages())
