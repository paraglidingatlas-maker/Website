#!/usr/bin/env python3
"""
The knowledge base drawings redrawn by lens (owner, 26 Sep 2026: "all", after
samples/drawings-expert.html). Each drawing takes the approach that fits it:

  computed   physics the page states, worked out rather than sketched
             (a panel method for the brakes, the standard atmosphere for
             speed and pressure with height, areas to scale)
  painted    scenes composed as a picture: one light, one focal point,
             tonal depth, orange only on the subject
  phone      every drawing in a band gets its own phone version, stacked
             and at reading size, in place of a 720px drawing scrolled
             sideways

Nothing new is claimed: every label and number is the page's own, as in the
drawing it replaces.

This module is the registry: tools/v4_pass.py places what it lists
(kb_figure), tools/v4_kbsvg.py leaves these names alone, and main() writes
the wide versions to prototypes/v4/img/kb/ for the index and the menu.

    python3 tools/v4_lens.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "prototypes", "v4", "img", "kb")


def registry():
    """name -> (wide drawing, phone drawing or None), both v4_draw.Drawing, built on demand."""
    import v4_expert as X
    import v4_darkside as DS
    reg = {
        "kb-flight-mechanics-brakes": (lambda: X.brakes_drawing(), lambda: X.brakes_drawing(True)),
        "kb-meteorology": (lambda: X.meteo_drawing(), None),
        "kb-navigators": (lambda: X.map_drawing(), None),
    }
    for name, fn in DS.drawings_fns().items():
        reg[name] = (fn, DS.phone_fns().get(name))
    for mod in ("v4_computed", "v4_phone", "v4_phone2", "v4_painted", "v4_rest"):
        try:
            m = __import__(mod)
        except ImportError:
            continue
        reg.update(m.registry())
    return reg


# a figure's key, where the page's caption describes the drawing it replaces: {page: [(old, new)]}. The notes a
# drawing carried in small spaced capitals ("SCHEMATIC", "2D INVISCID...", "THE SLANT...") are in its caption now,
# in sentence case, or were there already (audit 22 Dec 2026, 8.4); entries apply in order, so a later one may
# carry on from an earlier one's words.
LEGENDS = {
    "knowledge-base/sky-gods.html": [
        ("Rounded, as he gives them.",
         "Rounded, as he gives them. The grey line: what thinner air alone does to the same wing, from the standard "
         "atmosphere."),
        ("Rounded, as he gives them. The grey line:", "Rounded, as he gives them; his figures are in orange. The grey line:"),
        ("then a turn away to land.", "then a turn away to land. Schematic."),
    ],
    "knowledge-base/weather-patterns.html": [
        ("about 1,000 to 3,000 metres.",
         "about 1,000 to 3,000 metres. In the drawing, each pressure also lands where the standard atmosphere puts it."),
        ("Resolutions as he gives them.",
         "Resolutions as he gives them; each circle is that many kilometres across, all to one scale."),
        ("a local effect that none of the models predict.", "a local effect that none of the models predict. Schematic."),
    ],
    "knowledge-base/know-your-equipment.html": [
        ("Schematic, not measured data.",
         "Schematic, not measured data. Under each curve, its jerk: the rate at which G changes, worked out from it."),
    ],
    "knowledge-base/risk-vs-reward.html": [
        ("let a buddy tell you when your speech changes.",
         "let a buddy tell you when your speech changes. The orange line in the drawing: the oxygen in each breath as a "
         "share of sea level, from the standard atmosphere."),
    ],
    "knowledge-base/flight-mechanics.html": [
        ("Orange: where the lift acts. Grey: drag.",
         "Orange: the suction along the upper surface and where the lift acts. Grey: the airflow. Computed with a "
         "2D panel method at an illustrative 6°; it does not model drag."),
        ("Computed with a 2D panel method at an illustrative 6°; it does not model drag.",
         "Computed with a 2D inviscid panel method at an illustrative 6°: it does not model drag or separation, so the "
         "suction under heavy brake is overstated."),
    ],
    "knowledge-base/storytellers.html": [
        ("and a landing short of the beach.", "and a landing short of the beach. Schematic."),
    ],
    "knowledge-base/navigators.html": [
        ("rather than on the face.", "rather than on the face. Schematic."),
        ("Episode 7, chapter 8</a>. Schematic.", "Episode 7, chapter 8</a>. Schematic; heights are above the ground."),
    ],
    "knowledge-base/living-the-dream.html": [
        ("then the easy way down through fresh snow.", "then the easy way down through fresh snow. Schematic."),
    ],
    "knowledge-base/the-dark-side.html": [
        ("The argument is over where one ends and the next begins.",
         "The argument is over where one ends and the next begins. Drawing after Bill Hughes and Goran Dimiskovski, "
         "Episode 60, chapter 5; schematic."),
        ("Episode 56, chapter 5</a>. Schematic, not to scale.",
         "Episode 56, chapter 5</a>. Schematic, not to scale: bar length is the speed range from trim to full bar."),
    ],
    "knowledge-base/brand-stories.html": [
        ("Episode 51, chapter 8</a>. Schematic.", "Episode 51, chapter 8</a>. Schematic: planforms, leading edge at the top."),
    ],
    "knowledge-base/new-technologies.html": [
        ("Episode 44, chapter 3</a>. Schematic, not a real wing.",
         "Episode 44, chapter 3</a>. Schematic, not a real wing: four-digit profiles at the thicknesses and attachment "
         "points given above."),
        ("Episode 49, chapter 6</a>. Drawings schematic.",
         "Episode 49, chapter 6</a>. Supair&#x27;s drag figures for pilot and harness; drawings schematic."),
    ],
}


def legends(rel, src):
    """Idempotent: a key that extends the page's sentence is added once, and a repeat is folded back."""
    for old, new in LEGENDS.get(rel, ()):
        if new.startswith(old):
            tail = new[len(old):]
            while new + tail in src:
                src = src.replace(new + tail, new)
        if new not in src:
            src = src.replace(old, new)
    return src


_CACHE = {}


def names():
    if "names" not in _CACHE:
        _CACHE["names"] = tuple(registry())
    return _CACHE["names"]


def build(name):
    """(wide svg, phone svg or None) for one name; each built once per run."""
    if name not in _CACHE:
        wide, phone = registry()[name]
        _CACHE[name] = (wide().svg(), phone().svg() if phone else None)
    return _CACHE[name]


# The drawings a page paints as a picture behind a block, as a CSS background: the hub's levels (--art), the Next
# card (--nx-art) and the menu's Knowledge Base card. A background is drawn on its own: the page's fonts and the kit's
# styles (src/v2.css, shared_css()) do not reach it, so its words came out in the browser's serif ("one thermal ahead
# is what leading points pay for" in Times on the World Cups card, the meteorology "L" on the hub) and its kit lines
# black (audit 22 Dec 2026, 8.7). These copies, <name>-art.svg, carry no words and none of the lines that only serve
# them (the kit's notes, tools/v4_draw.py note()), and bring the kit's styles with them.
ART = ("kb-core-series", "kb-competitions", "kb-meteorology", "kb-industry", "kb-technical", "kb-weather-patterns",
       "kb-flight-mechanics", "kb-risk-vs-reward", "kb-sky-gods", "kb-navigators", "kb-storytellers",
       "kb-living-the-dream", "kb-world-cups", "kb-resources-tools-tips", "kb-know-your-equipment",
       "kb-new-technologies", "kb-brand-stories", "kb-the-dark-side")
ART_VIEW = {"kb-living-the-dream": "0 0 2400 712", "kb-storytellers": "0 0 2400 832"}   # the maps without their legend row


def art(svg, view=None):
    """A drawing as a wordless picture: no text, no notes, no title (it is decoration there), the kit's styles in."""
    import re
    s = re.sub(r"<text\b.*?</text>", "", svg, flags=re.S)
    s = re.sub(r'<g class="kn">.*?</g>', "", s, flags=re.S)
    s = re.sub(r"<title\b.*?</title>|<desc\b.*?</desc>", "", s, flags=re.S)
    s = re.sub(r'\s(?:role|aria-labelledby)="[^"]*"', "", s)
    if view:
        s = re.sub(r'viewBox="[^"]*"', 'viewBox="%s"' % view, s, count=1)
    s = unpaint(s)
    root = s[:s.index(">") + 1]
    if re.search(r'class="dk\b', root) and "<style" not in s:
        import v4_draw
        s = root + "<style>%s</style>" % " ".join(v4_draw.shared_css().split()) + s[len(root):]
    import v4_ux                       # in relative steps, as the pages carry them (a third lighter)
    return v4_ux.drawings_relative(s.strip()) + "\n"


def unpaint(s):
    """A drawing that dissolves part of itself into the page by painting the page's colour over it (a rect filled
    with a gradient of #141519, as v4_painted.fade_left and the meteorology low do): behind a card that paint is a
    dark block. Here what it covered is made transparent over the same span instead (a mask, the paint's opacity
    turned round), and the paint goes, with the solid page-coloured rect that may follow it."""
    import re
    grads = {m.group(1): m for m in re.finditer(r'<linearGradient id="([\w-]+)"([^>]*)>(.*?)</linearGradient>', s, re.S)}
    num = lambda a, k, dflt: float((re.search(r'\b%s="([\d.-]+)%%?"' % k, a) or [None, dflt])[1])
    n = 0
    while True:
        hit = None
        for m in re.finditer(r'<rect ([^>]*)fill="url\(#([\w-]+)\)"([^>]*)/>', s):
            g = grads.get(m.group(2))
            if g and re.findall(r'stop-color="([^"]+)"', g.group(3)) and \
                    set(re.findall(r'stop-color="([^"]+)"', g.group(3))) == {"#141519"} and "mask=" not in m.group(0):
                hit = (m, g)
                break
        if not hit:
            return s
        m, g = hit
        ra = m.group(1) + m.group(3)
        vw, vh = re.search(r'viewBox="[\d.-]+ [\d.-]+ ([\d.]+) ([\d.]+)"', s).groups()
        rx, ry = num(ra, "x", 0), num(ra, "y", 0)
        rw = float(vw) if 'width="100%"' in ra else num(ra, "width", vw)
        rh = float(vh) if 'height="100%"' in ra else num(ra, "height", vh)
        ga = g.group(2)
        if "userSpaceOnUse" in ga:
            x1, y1, x2, y2 = num(ga, "x1", 0), num(ga, "y1", 0), num(ga, "x2", 1), num(ga, "y2", 0)
        else:
            x1, y1, x2, y2 = (rx + num(ga, "x1", 0) * rw, ry + num(ga, "y1", 0) * rh,
                              rx + num(ga, "x2", 1) * rw, ry + num(ga, "y2", 0) * rh)
        stops = "".join('<stop offset="%s" stop-color="#fff" stop-opacity="%g"/>' % (
            st.group(1), round(1 - float((re.search(r'stop-opacity="([\d.]+)"', st.group(0)) or [0, 1])[1]), 4))
            for st in re.finditer(r'<stop offset="([\d.%]+)"[^>]*/>', g.group(3)))
        mid = "art-up%d" % n
        mask = ('<linearGradient id="%s-g" gradientUnits="userSpaceOnUse" x1="%g" y1="%g" x2="%g" y2="%g">%s</linearGradient>'
                '<mask id="%s" maskUnits="userSpaceOnUse" x="0" y="0" width="%s" height="%s">'
                '<rect width="%s" height="%s" fill="url(#%s-g)"/></mask>' % (mid, x1, y1, x2, y2, stops, mid, vw, vh, vw, vh, mid))
        after = m.end()
        solid = re.match(r'<rect x="0" y="0" width="[\d.]+" height="[\d.]+" fill="#141519"/>', s[after:])
        if solid:
            after += solid.end()
        body0 = s.index("</defs>") + len("</defs>") if "</defs>" in s else s.index(">") + 1
        s = (s[:body0] + '<g mask="url(#%s)">' % mid + s[body0:m.start()] + "</g>" + s[after:])
        s = s.replace("</defs>", mask + "</defs>", 1) if "</defs>" in s else s.replace(">", "><defs>%s</defs>" % mask, 1)
        n += 1


def art_source(name):
    """The drawing as the page shows it: a lens drawing built here, the three views from tools/v4_figs.py, the rest
    as tools/v4_kbsvg.py wrote them."""
    if name in names():
        return build(name)[0]
    if name == "kb-flight-mechanics":
        import v4_figs
        return v4_figs.three_view("wide")
    return open(os.path.join(OUT, name + ".svg"), encoding="utf-8").read()


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in names():
        open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(build(name)[0] + "\n")
    for name in ART:
        open(os.path.join(OUT, name + "-art.svg"), "w", encoding="utf-8").write(art(art_source(name), ART_VIEW.get(name)))
    print("v4 lens: %d drawings written, %d wordless copies for backgrounds" % (len(names()), len(ART)))


if __name__ == "__main__":
    main()
