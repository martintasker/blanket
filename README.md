# Blanket

## Spectre blanket

This generates a blanket design as follows:

- ![color palette](./out/spectre/palette.svg)

Orientation colouring:

- ![4000x3000 bitmap](./out/spectre/blanket-bitmap.jpeg)

Four-colouring:

- ![4000x3000 bitmap](./out/spectre/blanket-4-bitmap.jpeg)

First the colour palette:

- for fill, we use pale yellow (colour 0) plus six pastel colours (1-6) of equal perceptual lightness and chroma (OKLCH), with hues stepping evenly along an arc of the colour wheel from green through cyan, blue and magenta to red
- for outline, we use black

Then, the SVG: we draw

- the Spectre aperiodic tiling
- using colour 0 (pale yellow) for the 30-degree-aligned tiles
- using colours 1-6 (pastel hues) for the 60-degree-aligned tiles in the orientation colouring; in the four-colouring, only colours 2, 3, 5 and 6 (aqua, sky blue, pink, salmon) are used, assigned so that no two adjacent tiles share a colour
- using black for the boundary between each tile
- using 1cm spectre edges
- filling a grid 100cm x 75cm
- using an edge thickness of 0.5mm

Finally, the bitmap:

- render the SVG
- onto a 4000x3000 canvas (40 pixels per linear cm)

## Diamond blanket

This generates a blanket design as follows:

- ![color palette](./out/diamond/palette.svg)
- ![4000x3000 bitmap](./out/diamond/blanket-bitmap.jpeg)

Color palette: we'll use five colours:

- 0: #ddf
- 4: #226
- 1, 2, 3, linear interpolations between

These are all fill colours: we don't use an outline stroke.

The design is based around two shapes, of equal side length $d$:

- rhombus -- internal angles 45, 135, 45, 135 degrees
- square

The core motif is eight rhombi arranged so that each of their 45-degree angles meet in a single node; the edges are oriented right-left, up-down, and diagonals between. Let's call this motif a "star".

Thus the unit cell is $(2 + \sqrt 2) d$ high and wide. Also the squares in the tesselation are naturally formed by gaps between the rhombi in adjacent stars. _But_ while this produces super-squares of side $2d$, we want to consider squares of side $d$, so that there are four of them in each such gap.

To fit onto a canvas whose eventual aspect ratio will be 4:3 -- 4000x3000 pixels -- we'll use 12 motifs, 4 across by 3 down.

Now:

- each rhombus and each square (collectively, quad) are going to be divided along each edge into $N$ regions, thus giving $N^2$ sub-rhombi / sub-squares (quadlets) respectively
- thus the edge dimension of a quadlet is $d/N$
- each quad has $2N-1$ diagonal rows of quadlets, with respectively $1, 2, 3 ... N - 1, N, N-1, ... 3, 2, 1$ quadlets in each row

For colouring, we use N=5. Each quad then has 9 diagonal rows of quadlets, which we colour with palette values 0, 1, 2, 3, 4, 3, 2, 1, 0 in turn:

- on each rhombus, 0 is at a 45-degree corner (and so also at the opposite 45-degree corner); 4 is along the diagonal between the 135-degree corners
- on each square, 0 is at a corner where two 135-degree rhombus corners meet (and so also at the opposite corner); 4 is along the other diagonal
  - this applies to the axis-aligned squares and the diagonal-aligned squares alike
  - for an axis-aligned square, the corner opposite is the 4-node
- the same colouring rule is used throughout: there is no special treatment of any quadlets
- there is no outline: every quadlet is a plain fill. (The SVG gives each fill a hairline stroke of its own colour, only to close anti-aliasing seams between neighbours.)

## Running

The bitmap step needs cairosvg (which needs the cairo library; `brew install cairo`) and Pillow. Set up once:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

On macOS with Homebrew, cairosvg may not find the cairo library; if it fails to import, set `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib` first (e.g. `export DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib`).

Then:

```sh
.venv/bin/python src/palette.py
.venv/bin/python src/blanket_svg.py
.venv/bin/python src/blanket_bitmap.py
```
