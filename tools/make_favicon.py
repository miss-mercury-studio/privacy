#!/usr/bin/env python3
"""Make the site icons from a square source image (needs Pillow).

    python tools/make_favicon.py [src/favicon-source.jpg]

Writes favicon.ico (16/32/48), icon-192.png, icon-512.png and apple-touch-icon.png (180)
into the repo root. The source is cropped to a central square of CROP of its width first,
so the small sizes show the mark, not the frame around it.
"""
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CROP = 0.78


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "src" / "favicon-source.jpg"
    im = Image.open(src).convert("RGB")
    side = min(im.size)
    box = int(side * CROP)
    left, top = (im.width - box) // 2, (im.height - box) // 2
    im = im.crop((left, top, left + box, top + box))
    for name, size in (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180)):
        im.resize((size, size), Image.LANCZOS).save(ROOT / name, optimize=True)
    im.resize((256, 256), Image.LANCZOS).save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    print("wrote favicon.ico, icon-192.png, icon-512.png, apple-touch-icon.png")


if __name__ == "__main__":
    main()
