"""Turn the rendered photo spots into realistic pictures with local FLUX (nothing is uploaded).
  node argyle/views.mjs, then: uv run --no-project --with pillow python argyle/photos.py [spot | spot-night ...]
Finished ones are skipped unless named. SEED=8 gives another version."""
import os, sys, tempfile, time
from pathlib import Path
from PIL import Image
from flux import flux
D = Path(__file__).parent / "photos"; SEED = int(os.environ.get("SEED", 7))
SPOTS = {  # every opening, mirror and fitting in view is named, or the model turns doors into windows and sinks into hobs
 "living": "1922 Craftsman bungalow living room: red brick fireplace wall on the right with an oak mantel shelf and a framed mirror above it, two small windows either side of the chimney, built-in glass-fronted bookcase full of books, dark oak beams on a cream ceiling, sage green walls above dark oak panelling in this room only, upright piano at the left edge, oak library table with a flower vase on a red Persian rug, oak rocking chair, ceiling lamp with an opaque white glass bowl, and a wide opening between two oak posts to the dining room, whose walls are pale cream above orange-brown burlap",
 "dining": "1922 Craftsman dining room: round oak table with plates and a bouquet, oak chairs with green seats, faded pale blue and rust Persian rug, long oak sideboard, warm orange-brown burlap wall covering with a plate rail and a row of plates, pale cream wall above, ceiling lamp with an opaque white glass bowl, a closed dark wooden door in the back wall, a row of four windows with white lace curtains on the right",
 "kitchen": "1922 bungalow kitchen: white painted cupboards, white porcelain sink with drainboard under a window, antique black cast iron cookstove with flat round lids, a nickel oven door and no knobs, a brass kettle on it, a black shelf and flue pipe against the wall, closed dark wooden door, white subway tile, pale maple floor, corner of a small white table with fruit in the foreground",
 "hall": "narrow 1922 bungalow hallway: cream plaster walls, several closed dark oak panel doors on the left and one at the far end and one on the right, long red patterned runner carpet on an oak floor, one ceiling lamp with an opaque white milk glass bowl. There are no windows",
 "bath": "1922 bathroom: white roll-top bathtub on the right with a brass tap, the corner of a white cistern and a round wooden seat at the lower left edge, one window with a dark wooden frame, a plain empty tiled wall below the window with nothing on it, no sink, no wall lamp, white subway tile up to shoulder height, pale mint green wall above, black and white checkerboard floor",
 "bed1": "1922 bungalow bedroom: dark oak double bed with a patchwork quilt and white pillows, dusty rose striped floral wallpaper, closed dark oak door, pale blue Persian rug, oak chair, oak strip floor, window with white curtains at the left edge, ceiling lamp with an opaque white milk glass bowl",
 "bed2": "1922 bungalow bedroom: dark oak double bed with a white quilt with small blue stars, pale blue striped wallpaper, one window with white curtains, oak chair in the corner, oak strip floor, ceiling lamp with an opaque white milk glass bowl. No flowers",
 "front": "1922 Craftsman bungalow seen from the garden: dark brown cedar shingle walls, white trim, low pitched gabled roof and a smaller gabled porch roof in front, thick cream stucco porch columns, white balustrade, concrete steps with red flower boxes, window box with flowers, concrete path, lawn, flowering bushes, white picket fence, trees behind",
}
KEEP = "Keep the exact same camera angle and every wall, door, window, opening and object in exactly the same place, size and colour. Do not add, remove or move anything. "
DAY = "Turn this 3D render into a photorealistic architectural photograph of a {}. " + KEEP + "Real materials with fine texture, natural daylight, realistic soft shadows and reflections, shot on a full-frame camera. No people, no text."
NIGHT = "Turn this 3D render into a photorealistic architectural photograph, taken at night, of a {}. " + KEEP + "It is dark outside. Lit only by the warm glowing lamps{} already in the picture. Real materials with fine texture, cosy warm light, realistic soft shadows, shot on a full-frame camera. No people, no text."
all_ = [s + n for s in SPOTS for n in ("", "-night")]
def publish(): (D / "list.js").write_text("window.ARGYLE_PHOTOS = " + str([s for s in SPOTS if (D / f"{s}.jpg").exists() and (D / f"{s}-night.jpg").exists()]) + ";\n", encoding="utf-8")
for n in sys.argv[1:] or [a for a in all_ if not (D / f"{a}.jpg").exists()]:
    s = n.removesuffix("-night"); t = time.time(); p = NIGHT.format(SPOTS[s], " and the fire" if s == "living" else "") if n != s else DAY.format(SPOTS[s])
    Image.open(flux(p, Path(tempfile.gettempdir()) / f"argyle-{os.getpid()}.png", 1008, 672, SEED, D / "raw" / f"{n}.png")).convert("RGB").save(D / f"{n}.jpg", quality=91); publish(); print(f"wrote {n} in {time.time() - t:.0f}s", flush=True)
publish()
