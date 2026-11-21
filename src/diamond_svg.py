"""Diamond tiling of the blanket, as an SVG.

Stars of eight rhombi (45/135 degrees, side d) meet at their tips on a square
grid of spacing s = (2 + sqrt 2) d. The gaps between stars are squares of
side d: four axis-aligned ones around each grid corner, and one set at 45
degrees between each pair of horizontally or vertically adjacent stars.

Each rhombus and square (a "quad") is divided into N x N quadlets, and the
quadlets are coloured by diagonal row, 0 1 2 3 4 3 2 1 0 for N = 5, with
colour 0 at the starting corner and the opposite one: the 45-degree corners
of a rhombus; for a square, two opposite corners where 135-degree rhombus
corners meet (for an axis-aligned square, that is its far corner and the
4-node).
"""

import math
from pathlib import Path

from palette import diamond_colours as palette_colours

CELLS_ACROSS = 4
CELLS_DOWN = 3
WIDTH_CM = 200
HEIGHT_CM = 150

CELL_CM = WIDTH_CM / CELLS_ACROSS  # s
D_CM = CELL_CM / (2 + math.sqrt(2))  # side of every rhombus and square

# Each fill gets a hairline stroke in its own colour, to close the
# anti-aliasing seams between adjacent tiles (it is not an outline).
SEAM_CM = 0.03

QUADLETS_N = 5  # each quad edge is divided into this many quadlet edges
LAST_COLOUR = 4  # palette colours 0 .. 4 are graded across the rows and back


def unit(deg):
    return (math.cos(math.radians(deg)), math.sin(math.radians(deg)))


# Each quad is a parallelogram (p0, p1, p2, p3), starting at the node its
# colour gradient starts from, with p1 - p0 and p3 - p0 along its two edges.


def star(cx, cy):
    """Eight rhombi whose 45-degree angles all meet at the 8-node (cx, cy)."""
    rhombi = []
    for k in range(8):
        u, v = unit(45 * k), unit(45 * k + 45)
        rhombi.append(
            [
                (cx, cy),
                (cx + D_CM * u[0], cy + D_CM * u[1]),
                (cx + D_CM * (u[0] + v[0]), cy + D_CM * (u[1] + v[1])),
                (cx + D_CM * v[0], cy + D_CM * v[1]),
            ]
        )
    return rhombi


def corner_squares(px, py):
    """The four axis-aligned squares meeting at the 4-node (px, py).

    Each starts at the 4-node, so its far corner, where two 135-degree rhombus
    corners meet, is at the other end of the colour-0 diagonal.
    """
    return [
        [
            (px + sx * D_CM * a, py + sy * D_CM * b)
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))
        ]
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]


def diamond_square(qx, qy, start):
    """A square at 45 degrees, centred on (qx, qy).

    Its gradient starts at a vertex where two 135-degree rhombus corners meet:
    "left" for a square between horizontal neighbours, "top" for vertical
    ones. The opposite vertex is the same, so both ends of that diagonal are
    colour 0.
    """
    h = D_CM / math.sqrt(2)
    left, top, right, bottom = (qx - h, qy), (qx, qy - h), (qx + h, qy), (qx, qy + h)
    if start == "left":
        return [left, top, right, bottom]
    return [top, right, bottom, left]


def on_canvas(poly):
    return (
        max(x for x, _ in poly) > 0
        and min(x for x, _ in poly) < WIDTH_CM
        and max(y for _, y in poly) > 0
        and min(y for _, y in poly) < HEIGHT_CM
    )


def tiles(cull=True):
    """Every quad as (kind, poly), one cell's worth at a time.

    kind is "rhombus", "square" or "diamond". Cell (i, j) has its star at its
    centre, the corner squares around its top-left corner, and the diamonds
    on its left and top edge midpoints. Only quads touching the canvas are
    returned, unless cull is false.
    """
    s = CELL_CM
    out = []
    for i in range(-1, CELLS_ACROSS + 1):
        for j in range(-1, CELLS_DOWN + 1):
            out += [("rhombus", p) for p in star((i + 0.5) * s, (j + 0.5) * s)]
            out += [("square", p) for p in corner_squares(i * s, j * s)]
            out.append(("diamond", diamond_square(i * s, (j + 0.5) * s, "left")))
            out.append(("diamond", diamond_square((i + 0.5) * s, j * s, "top")))
    return [(kind, p) for kind, p in out if not cull or on_canvas(p)]


def quadlets(poly, n):
    """Yields (a, b, quadlet) for the n x n quadlets of a parallelogram.

    a and b count along p1 - p0 and p3 - p0; a + b is the diagonal row from
    p0's corner: 0 .. 2n-2, with 1, 2, ..., n, ..., 2, 1 quadlets in each.
    """
    (x0, y0), (x1, y1), _, (x3, y3) = poly
    ux, uy, vx, vy = (x1 - x0) / n, (y1 - y0) / n, (x3 - x0) / n, (y3 - y0) / n
    for a in range(n):
        for b in range(n):
            px, py = x0 + a * ux + b * vx, y0 + a * uy + b * vy
            yield a, b, [
                (px, py),
                (px + ux, py + uy),
                (px + ux + vx, py + uy + vy),
                (px + vx, py + vy),
            ]


def row_colour(row, n):
    """Palette colour for a diagonal row: 0, 1, .. LAST_COLOUR, .. 1, 0.

    Both opposite corners of a quad, at the ends of its diagonal, get colour 0.
    """
    return min(row, 2 * n - 2 - row) * LAST_COLOUR // (n - 1)


def blanket_svg(n=QUADLETS_N):
    palette = palette_colours()
    pieces = []
    for _, poly in tiles():
        for a, b, q in quadlets(poly, n):
            colour = row_colour(a + b, n)
            if on_canvas(q):
                pieces.append((colour, q))
    fills = [
        '  <polygon points="'
        + " ".join(f"{x:.3f},{y:.3f}" for x, y in q)
        + f'" fill="{palette[colour]}" stroke="{palette[colour]}" '
        f'stroke-width="{SEAM_CM}" stroke-linejoin="round"/>'
        for colour, q in pieces
    ]
    # Fill only: the diamond blanket has no outline stroke.
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{WIDTH_CM}cm" height="{HEIGHT_CM}cm" '
        f'viewBox="0 0 {WIDTH_CM} {HEIGHT_CM}">\n'
        f'<clipPath id="blanket"><rect width="{WIDTH_CM}" height="{HEIGHT_CM}"/></clipPath>\n'
        f'<g clip-path="url(#blanket)">\n'
        + "\n".join(fills)
        + "\n</g>\n</svg>\n"
    )


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "out" / "diamond" / "blanket-svg.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(blanket_svg())
    print(f"wrote {out}")
