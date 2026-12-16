#!/usr/bin/env python3
"""The speed record window moves to 2028 with the Kenya expeditions (owner, 14 Dec 2026: "Move record to 2028",
after the Kenya tours moved to 18 to 29 Jan and 1 to 12 Feb 2028; tools/v4_dates_2028.py).

The window stays 18 Jan to 12 Feb, only the year changes; the 26-day grid is the same (29 Feb 2028 falls after it).
Run once; each replacement must be found exactly as many times as given, or nothing is written.

The record page's sky (tools/v4_record.py SKY_AT) stays drawn for 6 Feb 2027: a year on, the sky at the same clock
time differs by about a quarter of a degree, so it was not redrawn.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

R = [
    ("18 Jan to 12 Feb 2027", "18 Jan to 12 Feb 2028"),
    ("18 January and 12 February 2027", "18 January and 12 February 2028"),
    ("and 12 February 2027, and how", "and 12 February 2028, and how"),
    ("26 days from 18 January to 12 February 2027", "26 days from 18 January to 12 February 2028"),
    ('<span class="wr-nw">12 Feb</span> 2027</h2>', '<span class="wr-nw">12 Feb</span> 2028</h2>'),
    ("expeditions (18 to 29 Jan, 1 to 12 Feb 2027)", "expeditions (18 to 29 Jan, 1 to 12 Feb 2028)"),
]

FILES = {
    "tools/v4_record.py": 7,
    "tools/v4_partners.py": 1,
    "prototypes/v4/record-attempt.html": 5,
    "prototypes/v4/partners.html": 1,
    "prototypes/v4/src/v4-menu.js": 1,
}


def main():
    out = {}
    for rel, want in FILES.items():
        p = os.path.join(ROOT, rel)
        s = open(p, encoding="utf-8").read()
        n = 0
        for a, b in R:
            n += s.count(a)
            s = s.replace(a, b)
        if n != want:
            sys.exit("%s: %d replacements, expected %d; nothing written" % (rel, n, want))
        out[p] = s
    for p, s in out.items():
        open(p, "w", encoding="utf-8").write(s)
        print("wrote", os.path.relpath(p, ROOT))


if __name__ == "__main__":
    main()
