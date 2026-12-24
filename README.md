# The Argyle

**A 1922 mail-order house you can look around in your browser.** It is rebuilt in 3D from one page of a Sears catalogue.
Click a room, pick a view, drag the clock to any hour, then change the furniture and the wallpaper.

**[Open the house: argyle.tejeshwarv.site](https://argyle.tejeshwarv.site)**

![Dragging the clock through a day, then swapping the table for a sofa](docs/tour.gif)

- [What you can do](#what-you-can-do)
- [How it works](#how-it-works): [the house](#one-drawing-becomes-a-house), [light](#light-worked-out-in-advance), [swapping furniture](#swapping-furniture-without-breaking-the-light), [phones](#keeping-it-light-enough-for-phones)
- [Run it](#run-it)
- [Tests](#tests)
- [What it doesn't do yet](#what-it-doesnt-do-yet)
- [Where things are](#where-things-are)

## What you can do

- **Look into every room.** The house opens with its roof off. Main rooms have up to five views, and the original floor plan
  works as a map.
- **See it at any hour.** A 24-hour slider moves the sun, the sky and the lamps. An orange band shows when direct sun really
  reaches the room you are in, based on where its windows face and what stands in the way.
- **Redecorate.** 30 things can be changed. 18 come in three shapes each, such as a library table, a sofa or a round table.
  The rest are rugs and walls. Fabrics, woods, bed covers, pictures, paints and wallpapers change separately.
- **Come back to it.** Choices are saved in the visitor's own browser. There is no account and no server.

![The house from above with its roof off](docs/house.jpg)

![The living room at 8 am, 2 pm, 6 pm and 9 pm](docs/hours.jpg)

## How it works

```mermaid
flowchart LR
  P["Floor plan, 1922"] --> W["world.html<br/>walls, rooms, furniture"]
  W -- "dump.mjs<br/>shape and sun positions" --> B["Blender Cycles<br/>bake.py"]
  B -- "light pictures,<br/>no colour of materials" --> W
  W --> V["Three.js + GLSL<br/>in the browser"]
  C["Visitor's choices<br/>hour, furniture, papers"] --> V
```

### One drawing becomes a house

The walls, doors, windows and rooms are typed in feet from the catalogue drawing, at the top of the script in `world.html`.
Code builds everything else from them, furniture included. There are no downloaded 3D models.

### Light worked out in advance

Soft light bouncing around a room is too slow to calculate live on a phone. Blender calculates it beforehand for nine moments of
the day and saves it as pictures. The page blends the two nearest moments as the clock moves. Lamps, the fireplace
and floor lamps have their own pictures, so they can be switched on and off.

The pictures hold **light only, never the colour of a surface**. A custom shader multiplies light and colour together in the browser.
That is why a wall can get new paper and still have the right sunlight on it.

### Swapping furniture without breaking the light

A new colour needs no new light, but a sofa does not cast a table's shadow. The obvious fix is to calculate light for every
combination, and 18 pieces with three shapes each make 3<sup>18</sup> of them, about 387 million.

Instead there are three sets of light: the house with every piece in its first shape, its second and its third. Around a
swapped piece the shader uses the set that matches it, and it fades to the neighbouring set with distance. Each set covers the
whole day, so the clock keeps working in a room of mixed styles. The extra sets download the first time somebody swaps a shape.

![The same room three ways, at 2 pm](docs/styles.jpg)

### Keeping it light enough for phones

- Phones and weaker graphics chips automatically get smaller pictures and simpler effects.
- Only the light needed for the current hour, and the hours next to it, stays in graphics memory.
- The build step bundles the script (175 KB compressed) and turns the pictures into WebP. The whole site, with both quality
  levels, is 34 MB, and a visitor downloads only part of it.

## Run it

You need Python 3 and a browser. Three.js loads from a CDN, so you also need to be online.

```sh
python argyle/serve.py
```

Then open <http://localhost:8123/world.html>. Add `?q=low` or `?q=high` to force a quality level.

To make the version for a web host, install [Bun](https://bun.sh) and [uv](https://docs.astral.sh/uv/), then:

```sh
npm install
npm run build
```

The site is written to `dist/argyle`. To change the house itself or calculate the light again, follow
[argyle/README.md](argyle/README.md). That part needs Blender.

## Tests

With the local server running:

```sh
npm install
npx playwright install chromium
npm test
```

Real browser sessions at desktop and phone size click through the rooms, move the clock, swap furniture, reload to check that
choices are kept, and feed in damaged saved data.

## What it doesn't do yet

- **Exact shadows between mixed pieces.** Where two swapped pieces stand close together, the shadow between them is a blend.
- **Colour bouncing off new choices.** A red sofa doesn't tint the wall beside it.
- **Moving furniture.** Pieces can be changed but not dragged around, because their light belongs to where they stand.
- **A real phone test.** It has been tested in a phone-sized desktop browser, not on a real phone.

## Where things are

| Path | What it does |
| --- | --- |
| `world.html` | The whole app: house, furniture, shader, controls |
| `argyle/bake.py` | Calculates the light in Blender |
| `argyle/dump.mjs` | Hands the house over to Blender |
| `argyle/sun.mjs` | Works out when direct sun reaches each room |
| `argyle/patterns.mjs` | Draws the wallpapers, fabrics and pictures added for redecorating |
| `argyle/bake/` | The finished light pictures; `options/` holds the ones for the other shapes |
| `argyle/build.mjs`, `argyle/pictures.py` | Make the version for a web host |
| `argyle/test.mjs`, `argyle/test-swap.mjs` | The tests |

## Credits

The plan and the painting are "The Argyle", Modern Home No. 7018 / 17018, from *Honor Bilt Modern Homes*, Sears, Roebuck and Co., 1922,
scanned by the [Internet Archive](https://archive.org/details/honorbiltmodernh00sear_1). It was published in the United States in 1922
and is in the public domain there.

Many of the material textures, and the pictures behind the "Realistic photo" button, were made with the FLUX.2 klein image model.
Built with [Three.js](https://threejs.org) (MIT) and [Blender](https://www.blender.org).
