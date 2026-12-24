"""Make the material pictures for world.html: uv run --no-project --with pillow --with numpy python argyle/textures.py [name ...]
Existing ones are skipped unless named. SEED=8 gives another version."""
import os, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from flux import flux
D = Path(__file__).parent / "tex"; D.mkdir(exist_ok=True)
FLAT = ". Photographed perfectly flat and straight on, filling the whole frame edge to edge, orthographic, even diffuse light, no shadows, no perspective, no border, no objects, no text. Sharp high resolution material scan"
T = {  # name: (prompt, seamless, normal strength)
 "oakfloor": ("Old oak strip flooring from 1922, narrow boards running vertically, warm honey brown varnish, fine grain, tight joints, slight wear", 1, 1.2),
 "maple": ("Maple strip flooring, narrow pale boards running vertically, satin varnish, subtle grain, tight joints", 1, 1.0),
 "oakdark": ("Quarter-sawn oak wood panel surface, fumed dark brown Craftsman finish, straight vertical grain with ray flecks, satin, single continuous board without joints", 1, .8),
 "porch": ("Painted tongue and groove porch floor boards running vertically, worn grey paint, narrow boards", 1, 1.2),
 "brick": ("Red clay brick wall in running bond, 1920s rough textured bricks in deep red and brown tones, light grey mortar joints", 1, 2.2),
 "shingle": ("Wall of dark brown stained cedar shingles in straight horizontal courses, staggered vertical joints, weathered wood grain", 1, 2.2),
 "roof": ("Roof of weathered red-brown cedar shingles in straight horizontal courses, staggered joints", 1, 2.4),
 "stone": ("Rough grey granite-dash stucco wall surface, small embedded stone aggregate in grey and buff", 1, 1.8),
 "stucco": ("Light cream grey rough cast stucco wall surface, fine sand texture", 1, 1.4),
 "plaster": ("Plain white hand-finished plaster wall, very subtle trowel texture, matte, uniform", 1, .6),
 "burlap": ("Golden brown woven burlap fabric wall covering, fine even weave", 1, 1.0),
 "grass": ("Short green lawn grass seen from directly above, dense, natural variation, a few clover leaves", 1, 1.6),
 "path": ("Old concrete sidewalk surface, light warm grey, fine aggregate, faint stains, no cracks and no joints", 1, .8),
 "road": ("Compacted gravel dirt road surface from above, light brown grey, small stones", 1, 1.4),
 "bark": ("Oak tree bark surface, deep vertical furrows, grey brown", 1, 2.5),
 "leather": ("Dark brown aged leather upholstery surface, fine natural grain", 1, 1.0),
 "green": ("Moss green wool upholstery fabric, fine tight weave", 1, 1.0),
 "linen": ("White washed cotton linen fabric, fine weave, soft subtle wrinkles", 1, .8),
 "paper1": ("Antique 1920s wallpaper, dusty rose ground with delicate cream floral stripes, small repeating roses, faded, matte", 1, .2),
 "paper2": ("Antique 1920s wallpaper, pale blue grey ground with fine white vertical stripes and tiny flower sprigs, faded, matte", 1, .2),
 "subway": ("Glossy white ceramic subway tiles in running bond, thin light grey grout", 1, 1.6),
 "marble": ("White glazed porcelain surface, plain, very slightly uneven", 1, .2),
 "rugred": ("Complete antique Persian carpet seen from directly above, deep red field with medallion, navy blue border, intricate ornament, whole rectangular rug exactly filling the frame", 0, .8),
 "rugblue": ("Complete antique Persian carpet seen from directly above, faded slate blue field, ivory and rust border, intricate ornament, whole rectangular rug exactly filling the frame", 0, .8),
 "runner": ("Complete antique Caucasian hallway runner carpet, long and narrow, seen from directly above, madder red field with a row of geometric medallions, navy and ochre border all round, whole runner exactly filling the frame", 0, .8),
 "quilt": ("Vintage 1920s patchwork quilt seen from directly above, squares of faded red, cream, navy and mustard cotton prints, hand stitched quilting lines, filling the frame", 1, 1.4),
 "quilt2": ("Vintage 1920s quilt seen from directly above, white cotton with small indigo blue star patches, hand stitched quilting lines, filling the frame", 1, 1.4),
}
def seamless(a, m=.16):  # cross-fade each edge with the opposite side
    for ax in (0, 1):
        a = np.moveaxis(a, ax, 0); n = len(a); k = int(n*m); t = np.linspace(0, 1, k)[:, None, None]; t = t*t*(3 - 2*t)
        a = np.concatenate([a[n - k:]*(1 - t) + a[:k]*t, a[k:n - k]]); a = np.moveaxis(a, 0, ax)
    return a
def even(a):  # remove large-scale light falloff so tiles do not show
    s = Image.fromarray(a.astype("uint8")).resize((8, 8), Image.BOX).resize(a.shape[1::-1], Image.BICUBIC); s = np.asarray(s.filter(ImageFilter.GaussianBlur(40)), float).mean(2, keepdims=True)
    return np.clip(a*(1 + (s.mean()/np.maximum(s, 8) - 1)*.85), 0, 255)
def normal(a, k):
    g = np.asarray(Image.fromarray(a.astype("uint8")).convert("L").filter(ImageFilter.GaussianBlur(1.1)), float)/255
    dx = (np.roll(g, -1, 1) - np.roll(g, 1, 1))*k*3; dy = (np.roll(g, -1, 0) - np.roll(g, 1, 0))*k*3; n = np.dstack([-dx, dy, np.ones_like(g)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return ((n*.5 + .5)*255).astype("uint8")
for n in sys.argv[1:] or [n for n in T if not (D / f"{n}.jpg").exists()]:
    p, s, k = T[n]; a = np.asarray(Image.open(flux(p + FLAT, Path(tempfile.gettempdir()) / f"tex-{os.getpid()}.png", *((512, 1536) if n == "runner" else ()), seed=int(os.environ.get("SEED", 7)))).convert("RGB"), float)
    if s: a = seamless(even(a))
    else: h, w = a.shape[:2]; a = a[int(h*.02):int(h*.98), int(w*.025):int(w*.975)]   # trim the floor showing round a rug
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")).resize((1024, 1024), Image.LANCZOS); im.save(D / f"{n}.jpg", quality=88); Image.fromarray(normal(np.asarray(im, float), k)).save(D / f"{n}_n.jpg", quality=88); print(n, flush=True)
