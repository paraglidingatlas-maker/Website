#!/usr/bin/env python3
"""
One name per guest (audit 22 Dec 2026, 2.7). The podcast's wall of names (tools/v4_award.py podcast_voices) and the
library's "Who Is Talking" with its count (tools/v4_library_refresh.py guest_list) read an episode's guest line
through names() below, so one person, or one company, is listed once under one name on both:

  - ALIAS: one person under two spellings or names. Heli Schrempf is Helmut Schrempf (owner, 17 Dec 2026; the
    library's rule since then, the wall's too now); Beni Kalin is Beni Kälin (the accented spelling, his own
    episode's).
  - WHOLE: a guest line that names one party and is not split at its "&": Finsterwalder & Charly, the carabiner
    maker whose whitepaper the episode reads (its owner is a Finsterwalder, the episode says), not two guests
    "Finsterwalder" and "Charly". The name is the one every page of the site already uses.

Not decided here (the owner's): Ouka, who shares a line with Shams ("Shams & Ouka"), stays a name of its own on
both lists until the owner says to leave Ouka out or to list the pair as one.

    from v4_guests import names, ALIAS     # names("Beni Kalin & Heli Schrempf") -> ["Beni Kälin", "Helmut Schrempf"]
"""
import re

ALIAS = {"Heli Schrempf": "Helmut Schrempf", "Beni Kalin": "Beni Kälin"}
WHOLE = ("Finsterwalder & Charly",)


def names(line):
    """The guests of one guest line, in order, each under its one name (the host included, as written)."""
    line = (line or "").strip()
    if not line:
        return []
    keep = {}
    for i, w in enumerate(WHOLE):
        if w in line:
            line = line.replace(w, "\x00%d\x00" % i)
            keep["\x00%d\x00" % i] = w
    out = []
    for part in re.split(r"\s*&\s*", line):
        part = keep.get(part.strip(), part.strip())
        if part:
            out.append(ALIAS.get(part, part))
    return out


if __name__ == "__main__":
    for t in ("Beni Kalin & Heli Schrempf", "Finsterwalder & Charly", "Shams & Ouka", "Beni Kälin", ""):
        print(repr(t), "->", names(t))
