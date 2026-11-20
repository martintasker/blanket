"""Diamond tiling of the blanket, as an SVG.

Stars of eight rhombi (45/135 degrees, side d) meet at their tips on a square
grid of spacing s = (2 + sqrt 2) d. The gaps between stars are squares of
side d: four axis-aligned ones around each grid corner, and one set at 45
degrees between each pair of horizontally or vertically adjacent stars.

Each rhombus and square (a "quad") is divided into N x N quadlets, and the
quadlets are coloured by diagonal row, from the quad's starting node.
"""

import math
from pathlib import Path

from palette import OUTLINE, fill_colours

CELLS_ACROSS = 4
CELLS_DOWN = 3
WIDTH_CM = 200
HEIGHT_CM = 150

CELL_CM = WIDTH_CM / CELLS_ACROSS  # s
D_CM = CELL_CM / (2 + math.sqrt(2))  # side of every rhombus and square
STROKE_CM = 0.05  # one pixel of the 4000px-wide bitmap, i.e. 0.5mm

QUADLETS_N = 3  # each quad edge is divided into this many quadlet edges
FIRST_COLOUR, LAST_COLOUR = 2, 6  # palette colours graded across the rows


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
    """The four axis-aligned squares meeting at the 4-node (px, py)."""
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

    It has no 8-node or 4-node, so its gradient starts at the vertex nearest
    an 8-node: "left" for a square between horizontal neighbours (the stars
    are equally near; take the one on the left), "top" for vertical ones.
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
    """Palette colour for a diagonal row: FIRST_COLOUR .. LAST_COLOUR."""
    span = LAST_COLOUR - FIRST_COLOUR
    return FIRST_COLOUR + round(row * span / (2 * n - 2))


def edge_key(p, q):
    return frozenset(((round(p[0], 3), round(p[1], 3)), (round(q[0], 3), round(q[1], 3))))


def edges(q):
    return [edge_key(q[i], q[(i + 1) % 4]) for i in range(4)]


def diamond_colours(poly, n, rhombus_edges):
    """Colour per quadlet (a, b) of a diamond square.

    Edge quadlets take the opposite colour (2 <-> 6, 3 <-> 5, ...) to the
    rhombus quadlet across their outer edge. Inner quadlets are interpolated: repeatedly set to the mean of their four
    neighbours until settled (harmonic interpolation), then rounded to a
    palette colour.
    """
    grid = {}
    for a, b, q in quadlets(poly, n):
        found = {rhombus_edges[e] for e in edges(q) if e in rhombus_edges}
        if len(found) > 1:
            raise RuntimeError(f"corner quadlet {a, b} borders rhombi of different colours")
        if found:
            grid[a, b] = FIRST_COLOUR + LAST_COLOUR - found.pop()
    fixed = set(grid)
    mean = sum(grid.values()) / len(grid)
    for a in range(n):
        for b in range(n):
            grid.setdefault((a, b), mean)
    for _ in range(500):
        for a in range(n):
            for b in range(n):
                if (a, b) not in fixed:
                    near = [grid[x] for x in ((a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)) if x in grid]
                    grid[a, b] = sum(near) / len(near)
    return {k: round(v) for k, v in grid.items()}


def blanket_svg(n=QUADLETS_N):
    palette = fill_colours()
    # Colour of each rhombus quadlet, by its edges, for the diamonds to oppose.
    rhombus_edges = {}
    for kind, poly in tiles(cull=False):
        if kind == "rhombus":
            for a, b, q in quadlets(poly, n):
                for e in edges(q):
                    rhombus_edges[e] = row_colour(a + b, n)

    pieces = []
    for kind, poly in tiles():
        diamond = diamond_colours(poly, n, rhombus_edges) if kind == "diamond" else None
        for a, b, q in quadlets(poly, n):
            colour = diamond[a, b] if diamond else row_colour(a + b, n)
            if on_canvas(q):
                pieces.append((colour, q))
    fills = [
        '  <polygon points="'
        + " ".join(f"{x:.3f},{y:.3f}" for x, y in q)
        + f'" fill="{palette[colour]}"/>'
        for colour, q in pieces
    ]
    outline = [
        "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in q) + "Z" for _, q in pieces
    ]
    # Outlines come after all fills so no tile's fill covers half of an edge.
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{WIDTH_CM}cm" height="{HEIGHT_CM}cm" '
        f'viewBox="0 0 {WIDTH_CM} {HEIGHT_CM}">\n'
        f'<clipPath id="blanket"><rect width="{WIDTH_CM}" height="{HEIGHT_CM}"/></clipPath>\n'
        f'<g clip-path="url(#blanket)">\n'
        + "\n".join(fills)
        + f'\n<path fill="none" stroke="{OUTLINE}" stroke-width="{STROKE_CM}" '
        f'stroke-linejoin="round" d="{" ".join(outline)}"/>\n'
        f"</g>\n</svg>\n"
    )


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "out" / "diamond" / "blanket-svg.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(blanket_svg())
    print(f"wrote {out}")
