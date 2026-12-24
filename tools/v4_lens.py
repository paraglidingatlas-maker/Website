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


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in names():
        open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(build(name)[0] + "\n")
    print("v4 lens: %d drawings written" % len(names()))


if __name__ == "__main__":
    main()
