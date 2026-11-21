# Blanket

## Spectre blanket

This generates a blanket design as follows:

- ![color palette](./out/spectre/palette.svg)

Orientation colouring:

- ![SVG](./out/spectre/blanket-svg.svg)
- ![4000x3000 bitmap](./out/spectre/blanket-bitmap.jpeg)

Four-colouring:

- ![SVG](./out/spectre/blanket-4-svg.svg)
- ![4000x3000 bitmap](./out/spectre/blanket-4-bitmap.jpeg)

First the colour palette:

- for fill, we use a palette of 7 colours from white to mid-blue, where mid-blue is #44f
- for outline, we use a dark blue #080822

Then, the SVG: we draw

- the Spectre aperiodic tiling
- using colour 0 (white) for the 30-degree-aligned tiles
- using colours 1-6 (light to mid-blue) for the 60-degree-aligned tiles
- using dark blue for the boundary between each tile
- using 3cm spectre edges
- filling a grid 200cm x 150cm
- using an edge thickness of 0.2cm

Finally, the bitmap:

- render the SVG
- onto a 4000x3000 canvas

## Diamond blanket

This generates a blanket design as follows:

- ![color palette](./out/diamond/palette.svg)
- ![SVG](./out/diamond/blanket-svg.svg)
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

For colouring, using N=3,

- use colors 2-6 of the palette above
- gradate from 2-6 starting at the 8-node for each sub-rhombus
- gradate from 2-6 starting at the 4-node for each axis-aligned sub-square
- for the smaller diagonal-aligned squares
  - for edge quadlets, colour _opposite_ to the adjacent colour of the adjacent rhombic quadlet -- ie, gradate in the opposite direction
  - internally, interpolate colour
- reduce the outlines -- use the same outline colour, and same stroke width, as in the Spectre tiling (and don't retain the original quad outlines)
