"""Diamond tiling of the blanket, as an SVG.

Stars of eight rhombi (45/135 degrees, side d) meet at their tips on a square
grid of spacing s = (2 + sqrt 2) d. The gaps between stars are squares of
side d: four axis-aligned ones around each grid corner, and one set at 45
degrees between each pair of horizontally or vertically adjacent stars.
"""

import math
from pathlib import Path

CELLS_ACROSS = 4
CELLS_DOWN = 3
WIDTH_CM = 200
HEIGHT_CM = 150

CELL_CM = WIDTH_CM / CELLS_ACROSS  # s
D_CM = CELL_CM / (2 + math.sqrt(2))  # side of every rhombus and square
STROKE_CM = 0.5
QUADLET_STROKE_CM = 0.15
QUADLETS_N = 3  # each quad edge is divided into this many quadlet edges

FILL = "#fff"
OUTLINE = "#000"


def unit(deg):
    return (math.cos(math.radians(deg)), math.sin(math.radians(deg)))


def star(cx, cy):
    """Eight rhombi whose 45-degree angles all meet at (cx, cy)."""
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
    """The four axis-aligned squares around (px, py)."""
    return [
        [
            (px + sx * D_CM * a, py + sy * D_CM * b)
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))
        ]
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]


def diamond_square(qx, qy):
    """A square at 45 degrees, centred on (qx, qy)."""
    h = D_CM / math.sqrt(2)
    return [(qx + h, qy), (qx, qy + h), (qx - h, qy), (qx, qy - h)]


def tiles():
    """Every tile touching the canvas, one cell's worth at a time.

    Cell (i, j) has its star at its centre, the corner squares around its
    top-left corner, and the diamonds on its left and top edge midpoints.
    """
    s = CELL_CM
    out = []
    for i in range(-1, CELLS_ACROSS + 1):
        for j in range(-1, CELLS_DOWN + 1):
            out += star((i + 0.5) * s, (j + 0.5) * s)
            out += corner_squares(i * s, j * s)
            out.append(diamond_square(i * s, (j + 0.5) * s))
            out.append(diamond_square((i + 0.5) * s, j * s))
    return [
        poly
        for poly in out
        if max(x for x, _ in poly) > 0
        and min(x for x, _ in poly) < WIDTH_CM
        and max(y for _, y in poly) > 0
        and min(y for _, y in poly) < HEIGHT_CM
    ]


def quadlet_lines(poly, n):
    """The internal grid lines dividing a parallelogram into n x n quadlets.

    poly is (p0, p1, p2, p3) going round the parallelogram; the quadlets are
    the cells of the grid spanned by u = p1 - p0 and v = p3 - p0.
    """
    (x0, y0), (x1, y1), _, (x3, y3) = poly
    ux, uy, vx, vy = x1 - x0, y1 - y0, x3 - x0, y3 - y0
    lines = []
    for k in range(1, n):
        t = k / n
        # parallel to v, offset along u; then parallel to u, offset along v
        lines.append(((x0 + t * ux, y0 + t * uy), (x0 + t * ux + vx, y0 + t * uy + vy)))
        lines.append(((x0 + t * vx, y0 + t * vy), (x0 + t * vx + ux, y0 + t * vy + uy)))
    return lines


def blanket_svg(quadlets=None):
    """quadlets: divide each quad into this many quadlets per edge, or None."""
    polys = tiles()
    fills = [
        '  <polygon points="'
        + " ".join(f"{x:.3f},{y:.3f}" for x, y in poly)
        + f'" fill="{FILL}"/>'
        for poly in polys
    ]
    outline = [
        "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in poly) + "Z" for poly in polys
    ]
    fine = ""
    if quadlets:
        segments = [
            f"M{a[0]:.3f},{a[1]:.3f} L{b[0]:.3f},{b[1]:.3f}"
            for poly in polys
            for a, b in quadlet_lines(poly, quadlets)
        ]
        fine = (
            f'\n<path fill="none" stroke="{OUTLINE}" stroke-width="{QUADLET_STROKE_CM}" '
            f'd="{" ".join(segments)}"/>'
        )
    # Outlines come after all fills so no tile's fill covers half of an edge.
    # The finer quadlet lines go under the quad outlines.
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{WIDTH_CM}cm" height="{HEIGHT_CM}cm" '
        f'viewBox="0 0 {WIDTH_CM} {HEIGHT_CM}">\n'
        f'<clipPath id="blanket"><rect width="{WIDTH_CM}" height="{HEIGHT_CM}"/></clipPath>\n'
        f'<g clip-path="url(#blanket)">\n'
        + "\n".join(fills)
        + fine
        + f'\n<path fill="none" stroke="{OUTLINE}" stroke-width="{STROKE_CM}" '
        f'stroke-linejoin="round" d="{" ".join(outline)}"/>\n'
        f"</g>\n</svg>\n"
    )


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "out" / "diamond" / "blanket-svg.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(blanket_svg(QUADLETS_N))
    print(f"wrote {out}")
