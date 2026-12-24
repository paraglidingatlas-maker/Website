#!/usr/bin/env python3
"""
The About page's trip cards at their own size (audit 22 Dec 2026, 9.6): a 480px and an 800px WebP copy of each
card's photograph in prototypes/v4/img/cards/, for the cards' srcset (a card is 190 to 340px wide, so a laptop takes
the 480 and a phone or a sharp screen the 800; they fetched the 1400 to 1600px originals, 74 to 278 KB each). Each
copy keeps its photograph's own shape (the card crops it to 4:3 as before). It also prints each photograph's average
colour, the card's placeholder while the picture comes (about.html, style="--ph:...").

A copy that exists is left alone, so a second run writes nothing.

    python3 tools/v4_card_copies.py
"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "prototypes", "v4", "img", "cards")
# copy name -> the original the page shows (the JPEG, not its WebP, so nothing is encoded twice)
CARDS = {
    "india-red-wing": "assets/destinations/india/gallery/red-wing.jpg",
    "kenya-crater": "assets/images/kenya-3.jpg",
    "panchgani-lake-wing": "prototypes/v4/img/panchgani/lake-wing.jpg",
    "kazakhstan-canyon": "assets/images/kazakhstan-1.jpg",
    "peru-coast": "assets/images/peru-1.jpg",
}
SIZES = {480: 78, 800: 80}    # width -> WebP quality


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, src in CARDS.items():
        with Image.open(os.path.join(ROOT, src)) as im:
            im = im.convert("RGB")
            for w, q in SIZES.items():
                p = os.path.join(OUT, "%s-%d.webp" % (name, w))
                if os.path.exists(p):
                    continue
                h = round(im.height * w / im.width)
                im.resize((w, h), Image.LANCZOS).save(p, "WEBP", quality=q, method=6)
                print("v4_card_copies: %s (%dx%d, %d KB)" % (os.path.relpath(p, ROOT), w, h, os.path.getsize(p) // 1024))
            r, g, b = im.resize((1, 1), Image.BOX).getpixel((0, 0))
            print("v4_card_copies: %-20s average colour #%02x%02x%02x" % (name, r, g, b))


if __name__ == "__main__":
    main()
