"""Write WebP copies of the gallery photos beside the JPG originals: python _src/make_webp.py

Long edge 1200 px, quality 80. The JPGs are kept (they are the <picture> fallback and the schema images).
Prints the width/height of every WebP so the <img> attributes in _src/pages/index.html can be checked.
"""
import glob, os
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LONG_EDGE = 1200

for src in sorted(glob.glob(os.path.join(ROOT, "img", "work", "*.jpg"))):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    scale = LONG_EDGE / max(im.size)
    if scale < 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    dst = os.path.splitext(src)[0] + ".webp"
    im.save(dst, "WEBP", quality=80, method=6)
    print(os.path.basename(dst), im.width, im.height, os.path.getsize(src), "->", os.path.getsize(dst))
