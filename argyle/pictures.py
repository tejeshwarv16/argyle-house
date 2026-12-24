"""Smaller pictures for the website, called by build.mjs: pictures.py <version folder> <site folder>"""
import sys
from pathlib import Path
from PIL import Image
S = Path(__file__).parent; V, OUT = Path(sys.argv[1]), Path(sys.argv[2]); Image.MAX_IMAGE_PIXELS = None
def put(src, dst, size=None, q=78):
    im = Image.open(src).convert("RGB"); dst.parent.mkdir(parents=True, exist_ok=True)
    if size and max(im.size) > size: k = size/max(im.size); im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS)
    im.save(dst, quality=q, method=6)
for f in sorted((S/"tex").glob("*.jpg")):
    sky, nrm = f.stem.startswith("sky"), f.stem.endswith("_n")
    put(f, V/"tex-l"/f"{f.stem}.webp", None if sky else 512 if nrm else 1024, 82 if sky else 76 if nrm else 74)
    if not nrm: put(f, V/"tex-s"/f"{f.stem}.webp", 1024 if sky else 512, 78 if sky else 72)
for f in sorted((S/"bake").glob("*.jpg")) + sorted((S/"bake"/"options").glob("*.jpg")):   # baked light: keep the resolution the page expects to look smooth
    n = f.relative_to(S/"bake").with_suffix(".webp"); put(f, V/"bake-l"/n, None, 86); put(f, V/"bake-s"/n, 1024 if f.stem in ("night", "dusk", "floor") else 2048, 84)
for f in sorted((S/"photos").glob("*.jpg")): put(f, V/"photos"/f"{f.stem}.webp", None, 82)
put(S/"exterior.jpg", V/"exterior.webp", None, 76); put(S/"plan.jpg", V/"plan.webp", None, 70)
im = Image.open(S/"photos"/"front.jpg").convert("RGB"); w, h = im.size; nh = round(w*630/1200); im.crop((0, (h - nh)//2, w, (h - nh)//2 + nh)).resize((1200, 630), Image.LANCZOS).save(OUT/"share.jpg", quality=84)
