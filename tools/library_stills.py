#!/usr/bin/env python3
"""Stills for the library from the podcast's own YouTube thumbnails.

    python3 tools/library_stills.py --raw DIR [--sheet PATH]

DIR holds <video_id>.jpg (the maxresdefault thumbnail, 1280x720). For every episode in episode-meta.json with a
video the biggest face is found (OpenCV's Haar cascade); the still is a square around the head and shoulders, and
a 4:3 crop around the head, a little wider than the square, for backgrounds. No face found: the right half, where the guest
usually stands on these thumbnails. tools/data/library-stills.json records what was done and takes overrides:
  {"slug": {"box": [x, y, side]}} sets the square by hand (thumbnail pixels); the 4:3 crop follows it.
Written: prototypes/v4/img/library/stills/s/<slug>.webp (square, 640 at most), w/<slug>.webp (4:3, 960x720 at most), p/<slug>.webp (5:6, 600x720 at most)
and r/<slug>.webp (the whole thumbnail, 480x270). Never larger than the thumbnail's own pixels: a crop smaller than the target is written at its own size
(Lanczos when it is reduced), so nothing is upscaled here. The grade is the same for all: colour eased, a touch darker and warmer, so 85 thumbnails
read as one set; then a light unsharp mask (radius 1.2, 60 %, threshold 2). The record keeps, for the p crop, where the face sits down it
("pface": [top, eyes, chin] as fractions of the crop's height; the phone frames the landing still with it).

    python3 tools/library_stills.py --raw DIR --films

--films (audit 22 Dec 2026, 7.7) writes only l/<slug>.webp for the films of the library's "Films and short pieces" band: the
whole thumbnail at 960x540, graded and sharpened as the rest, for the band's lead film, which shows it about 700 px wide (the
416 px row still was stretched there). It needs no OpenCV; neither do grade() and finish(), which tools/library_heads.py uses."""
import argparse, json, os, re
import numpy as np
try:
    import cv2                    # the face finder and the cuts; --films and the grade below do without it
except ImportError:               # pragma: no cover
    cv2 = None
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
META = os.path.join(ROOT, "episode-meta.json")
REC = os.path.join(ROOT, "tools", "data", "library-stills.json")
OUT = os.path.join(ROOT, "prototypes", "v4", "img", "library", "stills")


def grade(pil):
    pil = ImageEnhance.Color(pil).enhance(0.82); pil = ImageEnhance.Brightness(pil).enhance(0.92)
    r, g, b = pil.split(); r = r.point(lambda p: min(255, int(p * 1.04))); b = b.point(lambda p: int(p * 0.95))
    return Image.merge("RGB", (r, g, b))


def cut(img, x0, y0, w, h, tw, th):
    """The crop as RGB, reduced to tw x th when it is bigger, else kept at its own pixels (never upscaled)."""
    pil = Image.fromarray(cv2.cvtColor(img[y0:y0 + h, x0:x0 + w], cv2.COLOR_BGR2RGB))
    return pil.resize((tw, th), Image.LANCZOS) if w > tw else pil


def finish(pil): return grade(pil).filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))


def face_down(pil, cas):
    """Where the face sits down the portrait crop, [top, eyes, chin] as fractions of its height, or None when no face is found."""
    g = cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2GRAY); W, H = pil.size
    f = list(cas.detectMultiScale(g, 1.05, 4, minSize=(int(W * .3), int(W * .3))))
    if not f: return None
    x, y, w, h = max(f, key=lambda r: r[2] * r[3])
    return [round(y / H, 3), round((y + .42 * h) / H, 3), round(min(1, (y + 1.02 * h) / H), 3)]


def films(raw):
    """l/<slug>.webp: the whole thumbnail, 960x540 (never upscaled), for each film of the library's films band (the links in
    its .v4l-film-g grid on prototypes/v4/library-e1.html); the thumbnail is DIR/<video_id>.jpg as for the other stills"""
    page = open(os.path.join(ROOT, "prototypes", "v4", "library-e1.html"), encoding="utf-8").read()
    band = page[page.index('<div class="v4l-film-g">'):page.index('<div class="v4l-films-ft">')]
    slugs = list(dict.fromkeys(re.findall(r'<a class="v4l-film[^"]*" href="episodes/([^".]+)\.html"', band)))
    vid = {e["slug"]: e.get("video_id") for e in json.load(open(META))}
    os.makedirs(os.path.join(OUT, "l"), exist_ok=True)
    done = 0
    for slug in slugs:
        p = os.path.join(raw, (vid.get(slug) or slug) + ".jpg")
        if not vid.get(slug) or not os.path.exists(p):
            print("missing", slug); continue
        im = Image.open(p).convert("RGB")
        if im.size[0] > 960:
            im = im.resize((960, round(960 * im.size[1] / im.size[0])), Image.LANCZOS)
        finish(im).save(os.path.join(OUT, "l", slug + ".webp"), quality=80, method=6)
        done += 1
    print("film stills (l):", done, "of", len(slugs))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--raw", required=True); ap.add_argument("--sheet", default="")
    # --missing (chat 34): only the episodes with no still yet; an episode with no video takes its own artwork
    # (assets/podcast/artwork/<slug>.jpg, 1280x720) in place of the thumbnail
    ap.add_argument("--missing", action="store_true")
    ap.add_argument("--films", action="store_true")
    a = ap.parse_args()
    if a.films:
        return films(a.raw)
    if cv2 is None:
        raise SystemExit("library_stills: the face finder needs OpenCV (pip install opencv-python-headless)")
    rec = json.load(open(REC)) if os.path.exists(REC) else {}
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    ART = os.path.join(ROOT, "assets", "podcast", "artwork")
    eps = [e for e in json.load(open(META)) if e.get("video_id") or (a.missing and os.path.exists(os.path.join(ART, e["slug"] + ".jpg")))]
    if a.missing:
        eps = [e for e in eps if not os.path.exists(os.path.join(OUT, "s", e["slug"] + ".webp"))]
    for sub in ("s", "w", "r", "p", "t", "u"): os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    tiles = []
    for e in eps:
        p = os.path.join(a.raw, e["video_id"] + ".jpg") if e.get("video_id") else os.path.join(ART, e["slug"] + ".jpg")
        if not os.path.exists(p): print("missing", e["slug"]); continue
        img = cv2.imread(p); H, W = img.shape[:2]
        r = rec.get(e["slug"], {})
        if r.get("box"):
            x0, y0, s = r["box"]; how = "by hand"
        else:
            g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); faces = list(cas.detectMultiScale(g, 1.08, 5, minSize=(70, 70)))
            if faces:
                x, y, w, h = max(faces, key=lambda f: f[2] * f[3]); cx, cy = x + w / 2, y + h * 0.62; s = int(min(W, H, w * 1.8))
                x0 = int(np.clip(cx - s / 2, 0, W - s)); y0 = int(np.clip(cy - s / 2, 0, H - s)); how = "face"
            else:
                s = H; x0, y0 = W - H, 0; how = "no face: right side"
        rec[e["slug"]] = dict(r, video_id=e.get("video_id") or "", how=how, used=[int(x0), int(y0), int(s)])
        if (W, H) != (1280, 720): rec[e["slug"]]["size"] = [W, H]
        sq = cut(img, x0, y0, s, s, 640, 640)
        finish(sq).save(os.path.join(OUT, "s", e["slug"] + ".webp"), quality=84)
        wh = int(min(H, s * 1.15)); ww = int(wh * 4 / 3); cx = x0 + s / 2; cy = y0 + s / 2
        wx0 = int(np.clip(cx - ww / 2, 0, W - ww)); wy0 = int(np.clip(cy - wh / 2, 0, H - wh))
        wd = cut(img, wx0, wy0, ww, wh, 960, 720)
        finish(wd).save(os.path.join(OUT, "w", e["slug"] + ".webp"), quality=82)
        pw = int(s * 0.7); ph = int(min(H, pw * 1.2)); pw = int(ph / 1.2)                                 # p: a tight 5:6 portrait for the phone hero, the thumbnail's lettering outside
        px0 = int(np.clip(cx - pw / 2, 0, W - pw)); py0 = int(np.clip(cy - ph * 0.5, 0, H - ph))
        pt = cut(img, px0, py0, pw, ph, 600, 720)
        finish(pt).save(os.path.join(OUT, "p", e["slug"] + ".webp"), quality=82)
        fd = face_down(pt, cas)
        if fd: rec[e["slug"]]["pface"] = fd
        else: rec[e["slug"]].pop("pface", None)
        full = cut(img, 0, 0, W, H, 480, 270)                                                                # the whole thumbnail, for the rows
        finish(full).save(os.path.join(OUT, "r", e["slug"] + ".webp"), quality=80)
        for sub, size in (("t", (416, 234)), ("u", (288, 162))):                                       # the episode rows: sized to how they are shown (desktop 208 px at 2x, phone 128 px at 2x), no sharpening
            grade(cut(img, 0, 0, W, H, *size)).save(os.path.join(OUT, sub, e["slug"] + ".webp"), quality=75, method=6)
        tiles.append((e["slug"], e.get("guest", ""), how, sq.resize((150, 150), Image.LANCZOS)))
    json.dump(rec, open(REC, "w"), indent=1, sort_keys=True)
    if a.sheet:
        cols = 9; rows = (len(tiles) + cols - 1) // cols; S = Image.new("RGB", (cols * 160 + 10, rows * 190 + 10), (20, 21, 25)); d = ImageDraw.Draw(S)
        for i, (slug, guest, how, t) in enumerate(tiles):
            x = 10 + (i % cols) * 160; y = 10 + (i // cols) * 190; S.paste(t, (x, y))
            d.text((x, y + 153), (guest or slug)[:22], fill=(246, 244, 244)); d.text((x, y + 166), ("%d " % (i + 1)) + how[:20], fill=(255, 117, 23) if "no face" in how else (154, 154, 163))
        S.save(a.sheet); print("sheet", S.size)
    print("stills", len(tiles), "no face:", sum(1 for t in tiles if "no face" in t[2]))


if __name__ == "__main__":
    main()
