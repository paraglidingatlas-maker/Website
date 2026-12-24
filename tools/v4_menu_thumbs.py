#!/usr/bin/env python3
"""The full-screen menu's card pictures, small (audit 22 Dec 2026, 10.2).

The menu (src/v4-menu.js) showed each section on its full-size photograph: the Expeditions card alone fetched the
India hero, 373 KB, for a card a quarter of the screen wide and dimmed. These are the same photographs cut for the
card, about 40 KB at most, in prototypes/v4/img/menu/, which the menu's script warms as soon as the pointer
reaches Search or the menu button. The About card's portrait (31 KB) and the Knowledge Base drawing are small
already and stay as they are.

    python3 tools/v4_menu_thumbs.py

A second run writes the same files (Pillow's WebP encoder is deterministic for the same input and settings).
"""
import os

from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "prototypes", "v4", "img", "menu")

# name: (source, crop box or None, width, softening radius, WebP quality). The India snowline is fine rock and snow
# end to end, which WebP spends most of its bytes on; a little softening, which the card's dimming hides, brings it
# to about 40 KB. The crop keeps the wing and the ridge, the part a card shows at every width.
CARDS = {
    "expeditions": ("assets/destinations/india/hero/snowline.webp", (150, 0, 1650, 1200), 720, 0.8, 58),
    "podcast": ("assets/images/pod-hero-gemona.webp", None, 1200, 0, 62),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (src, box, width, soften, quality) in CARDS.items():
        im = Image.open(os.path.join(ROOT, src)).convert("RGB")
        if box:
            im = im.crop(box)
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        if soften:
            im = im.filter(ImageFilter.GaussianBlur(soften))
        path = os.path.join(OUT, name + ".webp")
        im.save(path, "WEBP", quality=quality, method=6)
        print("v4_menu_thumbs: %s %dx%d %d KB" % (os.path.relpath(path, ROOT), im.width, im.height, os.path.getsize(path) // 1024))


if __name__ == "__main__":
    main()
