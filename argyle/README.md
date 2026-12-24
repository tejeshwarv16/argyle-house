# Rebuilding the Argyle
Open: run `python argyle/serve.py` and open http://localhost:8123/world.html. Click a room, choose a view, drag the time slider. `?nobake` shows it without the calculated light, `?q=low` / `?q=high` force a quality level.
Change this room: visitors can swap furniture, rugs, fabrics, wood, pictures, paint and wallpaper. Choices stay in their own browser. The version from before this feature is in `before-choices/` (a local backup, not in the repo).
The earlier first-person version you could walk through is kept in `walkable-version/` (also only a local backup). To use it, copy its `world.html` back over the one in the main folder.

Where things are in `world.html`: `VIEWS` lists the views of each room, `DAY` the hours with their sun and sky, `SUN` when direct sun reaches each room. `SLOTS` lists the pieces people can swap and builds their two other styles; `FINISH` lists the fabrics, woods, papers, rugs and pictures.

- A new colour, fabric, paper or picture: add a line to `FINISH`. No light calculation needed, because the light pictures hold light only.
- A new or changed shape in `SLOTS`: `node argyle/dump.mjs`, then `"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P argyle/bake.py -- options 2048 256` (about 15 minutes). It fills `bake/options/`: one picture per hour, left half with every piece in its second style, right half in its third. The page uses each half only around pieces that have that style. Until this is done the page offers colours but no other shapes.
- The first styles are part of the house itself: after changing those, or walls, do all the steps below and the options light too.

After moving walls, doors or furniture, with the local server on port 8123:
1. `node argyle/dump.mjs` (run `npm install` once first) saves the house shape and the hours
2. `"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P argyle/bake.py -- 4096 256` calculates the light for every hour (about 2 to 3 minutes each; add names such as `h07 dusk` to do only those, or use `2048 64` for a quick draft)
3. `node argyle/sun.mjs` prints the `SUN` table to paste into `world.html`
4. `node argyle/views.mjs` renders the photo spots (the first view of each room, 2 pm and 9 pm)
5. `uv run --no-project --with pillow python argyle/photos.py <spot> <spot>-night` remakes photos. Compare each with `photos/raw`.

Only an hour's sun changed? Do steps 1 and 2 with that hour's name, then 3. The page only notices outdated light when the number of 3D points changes. Moving a chair doesn't change it, so always redo step 2 after moving something.

Materials: `argyle/textures.py`, `argyle/skies.py` (both need the FLUX model in `ai-models/flux-klein`), and `argyle/patterns.mjs`, which draws the patterns and pictures for swapping with code. All pictures are made on this computer. Close game tabs first: they share the graphics card.

Check after a change (server running on port 8123): `node argyle/test.mjs desktop gpu ""` and `node argyle/test.mjs phone gpu "q=low"`. Swapping: `node argyle/test-swap.mjs desktop gpu ""` and `node argyle/test-swap.mjs phone gpu "q=low"`. Every line should say pass.
