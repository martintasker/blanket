# Blanket

## Spectre blanket

This generates a blanket design as follows:

* ![color palette](./out/spectre/palette.svg)

Orientation colouring:

* ![SVG](./out/spectre/blanket-svg.svg)
* ![4000x3000 bitmap](./out/spectre/blanket-bitmap.jpeg)

Four-colouring:

* ![SVG](./out/spectre/blanket-4-svg.svg)
* ![4000x3000 bitmap](./out/spectre/blanket-4-bitmap.jpeg)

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

* ![color palette](./out/diamond/palette.svg)
* ![SVG](./out/diamond/blanket-svg.svg)
* ![4000x3000 bitmap](./out/diamond/blanket-bitmap.jpeg)
