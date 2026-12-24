#!/usr/bin/env python3
"""Head tiles for the library's guests (audit 22 Dec 2026, 7.7, library-3).

The tiles of "Who Is Talking" were the square stills (img/library/stills/s/: a square 1.8 faces wide around the biggest face
of the episode's YouTube thumbnail), so the thumbnail's lettering came into them ("IG", "THE UN TRU", the "AUDIO ONLY"
badge), and the two guests of a two-guest episode both showed the bigger face. A tile is now a head crop, or the initials:

  - from the portrait still (p/, cut with the thumbnail's lettering outside it) and where the face sits down it
    (tools/data/library-stills.json "pface"): a square as wide as the portrait, the face's middle at 55 % of its height.
    Only from a one-guest episode: there the face found is the guest's;
  - by hand (tools/data/library-heads.json): a box on the thumbnail, for a guest named on it whose face the finder missed,
    or one of two guests named under their faces. Cut from the thumbnail (DIR/<video_id>.jpg, the maxresdefault, as for
    tools/library_stills.py --raw) and graded as the stills are;
  - neither: the guest's initials on the site's dark card, as every guest without a photo of their own (a guest who is not
    in the picture, or one of two whose thumbnail does not say which face is whose).

Written: img/library/stills/h/<still>.webp (from the portrait) and h/<still>--<guest>.webp (by hand), 320 px at most, never
upscaled (a tile is at most about 130 px wide, 260 at 2x). tools/v4_library_refresh.py asks pick() for each guest, and a
missing tile from a portrait is made there; the by-hand ones are made here (they need the thumbnails):

    python3 tools/library_heads.py [--raw DIR]
"""
import json
import os
import re
import sys
import unicodedata

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
STILLS = os.path.join(V4, "img", "library", "stills")
HEADS = os.path.join(ROOT, "tools", "data", "library-heads.json")
REC = os.path.join(ROOT, "tools", "data", "library-stills.json")
META = os.path.join(ROOT, "episode-meta.json")
SIZE = 320
FACE_AT = 0.55            # the face's middle, down the tile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4_guests import names as guest_names  # noqa: E402


def gkey(name):
    """'Adrià Grau' -> 'adria-grau'"""
    s = "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def load_hand():
    if not os.path.exists(HEADS):
        return {}
    return {k: v for k, v in json.load(open(HEADS, encoding="utf-8")).items() if not k.startswith("_")}


def rel(*parts):
    return "/".join(("img", "library", "stills") + parts)


def save(im, path):
    if im.size[0] > SIZE:
        im = im.resize((SIZE, SIZE), Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, quality=82, method=6)


def has_face(still, rec):
    r = rec.get(still, {})
    return bool(r.get("pface")) or r.get("how") == "face"


def from_portrait(still, rec, make=True):
    """the head tile cut from the portrait still, or None when no face was found for it. Where the face was found on the
    thumbnail but not again in the portrait (no "pface"), the square still is the source: it is centred on the face (the
    face's box at its middle across, its middle 0.43 down), and the tile is its middle 0.7, as wide as a portrait."""
    out = os.path.join(STILLS, "h", still + ".webp")
    if os.path.exists(out):
        return rel("h", still + ".webp")
    r = rec.get(still, {})
    pf = r.get("pface")
    src = os.path.join(STILLS, "p" if pf else "s", still + ".webp")
    if not has_face(still, rec) or not os.path.exists(src) or not make:
        return None
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if pf:
        side, x0, mid = min(w, h), 0, (pf[0] + pf[2]) / 2 * h
    else:
        side = round(0.7 * w)
        x0, mid = round((w - side) / 2), 0.433 * h
    y0 = int(round(min(max(mid - FACE_AT * side, 0), h - side)))
    save(im.crop((x0, y0, x0 + side, y0 + side)), out)
    return rel("h", still + ".webp")


def by_hand(name, ent, raw=None):
    """the head tile cut by hand from the thumbnail; made when missing and the thumbnails are given, else None"""
    fn = "%s--%s.webp" % (ent["still"], gkey(name))
    out = os.path.join(STILLS, "h", fn)
    if os.path.exists(out):
        return rel("h", fn)
    if not raw:
        return None
    vid = {e["slug"]: e.get("video_id") for e in json.load(open(META, encoding="utf-8"))}.get(ent["still"])
    src = os.path.join(raw, (vid or "") + ".jpg")
    if not vid or not os.path.exists(src):
        print("library_heads: no thumbnail for %s (%s)" % (name, src))
        return None
    from library_stills import finish          # the stills' own grade and sharpening
    x, y, s = ent["box"]
    im = Image.open(src).convert("RGB").crop((x, y, x + s, y + s))
    if s > SIZE:
        im = im.resize((SIZE, SIZE), Image.LANCZOS)
    save(finish(im), out)
    return rel("h", fn)


def one_guest(line):
    return len(guest_names(line)) == 1


def pick(name, es, rec, hand=None, kept=None, raw=None, make=True):
    """the tile of one guest (es: their library entries, with "g" the guest line, "i" the still, "d" the date label):
    a path under prototypes/v4/, or None for the initials"""
    hand = load_hand() if hand is None else hand
    if name in hand:
        return by_hand(name, hand[name], raw) if hand[name] else None
    cands = [e for e in es if e.get("i") and one_guest(e.get("g")) and has_face(e["i"], rec)]
    best = [e for e in cands if rec.get(e["i"], {}).get("pface")]
    cands = best or cands
    if not cands:
        return None
    import datetime as D
    on = [e for e in cands if e["i"] == kept]
    e = on[0] if on else max(cands, key=lambda e: D.datetime.strptime(e["d"], "%d %B %Y") if e.get("d") else D.datetime(1, 1, 1))
    return from_portrait(e["i"], rec, make)


def main():
    raw = sys.argv[sys.argv.index("--raw") + 1] if "--raw" in sys.argv else None
    import v4_library_refresh as R
    s = open(R.PAGE, encoding="utf-8").read()
    d = json.loads(re.search(r'<script type="application/json" id="v4l-data">(.*?)</script>', s, re.S).group(1))
    rec = json.load(open(REC, encoding="utf-8"))
    hand = load_hand()
    n = ini = 0
    for name, es in R.guest_list(d["eps"]):
        if pick(name, es, rec, hand, raw=raw):
            n += 1
        else:
            ini += 1
    print("library heads: %d tiles, %d initials (%d set by hand)" % (n, ini, len(hand)))


if __name__ == "__main__":
    main()
