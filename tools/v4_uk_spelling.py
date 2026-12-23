#!/usr/bin/env python3
"""
UK spelling on the published English pages (audit 22 Dec 2026, 2.12): the site writes British English
("specialise", "organisers", "behaviour", "metres"), so a US spelling in the site's own words is a slip.

What is read: every English v4 page the switch publishes (tools/v2_site.py: not the prototype-only pages and
drafts, but library-live.html, which is published as library.html), its visible text only. What is left out on
purpose, with the reason:
  - the episode transcripts (div.cd-line) and every quotation (blockquote, q, a quote line such as the library's
    .v4l1-qt): the guests' own words as spoken, transcribed as heard;
  - head, script, style, svg, code and pre: not running text;
  - ALLOW below: names and titles that are written so by their owners (a product, a video's own title, a source's
    title, a licence's name), and the topic tags' names (TAG_WORDS: each is also the tag page's address, so a
    rename is a URL change and the owner's call; "Visualization" is the one today).

    python3 tools/v4_uk_spelling.py      # prints each slip with its page; "UK SPELLING: 0 words" when clean

It runs in tools/v4_gates.py, in both lanes (it reads files only, about 2 s).
"""
import glob
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2_site as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")

# US forms with their UK spelling; each matched as a whole word, any case. Words that are right in British
# English too (draft, program for software, license as a verb, practice as a noun) are not listed.
US = {
    "realize": "realise", "realized": "realised", "realizes": "realises", "realizing": "realising",
    "organize": "organise", "organized": "organised", "organizes": "organises", "organizing": "organising",
    "organizer": "organiser", "organizers": "organisers", "organization": "organisation",
    "organizations": "organisations", "specialize": "specialise", "specialized": "specialised",
    "specializes": "specialises", "specializing": "specialising", "recognize": "recognise",
    "recognized": "recognised", "recognizes": "recognises", "apologize": "apologise", "prioritize": "prioritise",
    "minimize": "minimise", "maximize": "maximise", "optimize": "optimise", "optimized": "optimised",
    "emphasize": "emphasise", "summarize": "summarise", "categorize": "categorise", "utilize": "utilise",
    "criticize": "criticise", "memorize": "memorise", "visualize": "visualise", "visualization": "visualisation",
    "standardize": "standardise", "standardized": "standardised", "finalize": "finalise", "customize": "customise",
    "authorize": "authorise", "authorized": "authorised", "characterize": "characterise", "stabilize": "stabilise",
    "stabilized": "stabilised", "synchronize": "synchronise", "familiarize": "familiarise",
    "analyze": "analyse", "analyzed": "analysed", "analyzes": "analyses", "analyzing": "analysing",
    "paralyze": "paralyse", "color": "colour", "colors": "colours", "colored": "coloured", "colorful": "colourful",
    "behavior": "behaviour", "behaviors": "behaviours", "behavioral": "behavioural", "honor": "honour",
    "honors": "honours", "honored": "honoured", "favorite": "favourite", "favorites": "favourites",
    "favor": "favour", "flavor": "flavour", "labor": "labour", "neighbor": "neighbour", "neighbors": "neighbours",
    "rumor": "rumour", "humor": "humour", "harbor": "harbour", "vapor": "vapour", "endeavor": "endeavour",
    "armor": "armour", "odor": "odour", "vigor": "vigour", "center": "centre", "centers": "centres",
    "centered": "centred", "theater": "theatre", "liter": "litre", "liters": "litres", "fiber": "fibre",
    "somber": "sombre", "traveler": "traveller", "travelers": "travellers", "traveled": "travelled",
    "traveling": "travelling", "canceled": "cancelled", "canceling": "cancelling", "modeled": "modelled",
    "modeling": "modelling", "labeled": "labelled", "labeling": "labelling", "fueled": "fuelled",
    "signaled": "signalled", "leveled": "levelled", "defense": "defence", "offense": "offence",
    "catalog": "catalogue", "airplane": "aeroplane", "airplanes": "aeroplanes", "aluminum": "aluminium",
    "maneuver": "manoeuvre", "maneuvers": "manoeuvres", "enrollment": "enrolment", "fulfill": "fulfil",
    "skillful": "skilful", "willful": "wilful", "gray": "grey", "meter": "metre", "meters": "metres",
    "kilometer": "kilometre", "kilometers": "kilometres", "centimeter": "centimetre", "centimeters": "centimetres",
    "millimeter": "millimetre", "millimeters": "millimetres", "practicing": "practising", "practiced": "practised",
    "jewelry": "jewellery", "mustache": "moustache", "plow": "plough", "cozy": "cosy",
}
RX = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(sorted(US, key=len, reverse=True)), re.I)
# written so by their owners: (page, the words around it); "*" for any page
ALLOW = [
    ("*", "Find, Center & Climb"),           # Brett Janaway's video, its own title (an episode's title)
    ("*", "Ozone Vapor"), ("*", "the Vapor"),  # Ozone's parakite, its name
    ("*", "Thermal structure and behavior"),  # a source's own title (W. M. Angevine, 2014)
    ("*", "Open Font License"),               # the SIL licence's name
]
# the topic tags' names (prototypes/v4/tags/<name>.html): the taxonomy's, and each is also an address
# (/tags/visualization); renaming one is a URL change with a redirect, the owner's call, so they pass here
TAG_WORDS = {w for f in glob.glob(os.path.join(V4, "tags", "*.html")) for w in os.path.basename(f)[:-5].split("-")}
STRIP = [
    re.compile(r"<head\b.*?</head>", re.S | re.I),
    re.compile(r"<(script|style|svg|template|code|pre|blockquote|q)\b.*?</\1\s*>", re.S | re.I),
    re.compile(r'<div class="cd-line">.*?</div>', re.S),                       # transcript lines
    re.compile(r'<(p|span|div)\b[^>]*\sclass="[^"]*(?:quote|-qt\b)[^"]*"[^>]*>.*?</\1>', re.S),   # quotations
]


def pages():
    out = []
    for path in sorted(glob.glob(os.path.join(V4, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(path, V4).replace(os.sep, "/")
        if re.match(r"(?:de|fr|es|zh|lib|samples)/", rel):
            continue
        if S.proto_only(rel) and rel not in S.LIVE_FROM.values():
            continue
        out.append(rel)
    return out


def slips(rel):
    src = open(os.path.join(V4, rel), encoding="utf-8").read()
    for rx in STRIP:
        src = rx.sub(" ", src)
    found = []
    for raw in re.findall(r">([^<>]+)<", src):
        t = html.unescape(raw)
        for m in RX.finditer(t):
            near = t[max(0, m.start() - 60):m.end() + 60]
            if m.group(1).lower() in TAG_WORDS or any((pg in ("*", rel)) and words in near for pg, words in ALLOW):
                continue
            found.append((m.group(1), US[m.group(1).lower()], " ".join(near.split())))
    return found


def main():
    n = 0
    for rel in pages():
        for us, uk, near in slips(rel):
            n += 1
            print("%s: %s (%s)  ...%s..." % (rel, us, uk, near))
    print("UK SPELLING: %d words" % n)
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
