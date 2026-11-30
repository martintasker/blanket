"""Spectre aperiodic tiling of the blanket, as an SVG.

The substitution system follows Smith, Myers, Kaplan & Goodman-Strauss,
"A chiral aperiodic monotile" (2023).
"""

import math
from pathlib import Path

from palette import EDGE_MM, OUTLINE, fill_colours

EDGE_CM = 3  # spectre edge length
WIDTH_CM = 200
HEIGHT_CM = 150
STROKE_CM = EDGE_MM / 10
ITERATIONS = 4  # supertile level; big enough to cover the whole grid
PALETTE_COLOURS = (2, 3, 5, 6)  # the four palette colours used besides colour 0

SQRT3_2 = math.sqrt(3) / 2


def spectre_points(a):
    """The 14 vertices of a Spectre with all edges of length `a`."""
    h = a * SQRT3_2
    half = a / 2
    return [
        (0, 0),
        (a, 0),
        (a + half, -h),
        (a + half + h, -h + half),
        (a + half + h, -h + a + half),
        (2 * a + half + h, -h + a + half),
        (3 * a + h, a + half),
        (3 * a, 2 * a),
        (3 * a - h, 2 * a - half),
        (2 * a + half - h, h + 2 * a - half),
        (a + half - h, h + 2 * a - half),
        (half - h, h + 2 * a - half),
        (-h, 2 * a - half),
        (0, a),
    ]


# Affine transforms are (a, b, c, d, e, f): x' = a*x + b*y + e, y' = c*x + d*y + f.
IDENTITY = (1, 0, 0, 1, 0, 0)


def rot(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (c, -s, s, c, 0, 0)


def mul(p, q):
    """Transform equivalent to applying q, then p."""
    return (
        p[0] * q[0] + p[1] * q[2],
        p[0] * q[1] + p[1] * q[3],
        p[2] * q[0] + p[3] * q[2],
        p[2] * q[1] + p[3] * q[3],
        p[0] * q[4] + p[1] * q[5] + p[4],
        p[2] * q[4] + p[3] * q[5] + p[5],
    )


def apply(t, pt):
    return (t[0] * pt[0] + t[1] * pt[1] + t[4], t[2] * pt[0] + t[3] * pt[1] + t[5])


def translate(dx, dy):
    return (1, 0, 0, 1, dx, dy)


MIRROR = (-1, 0, 0, 1, 0, 0)

# Which sub-supertiles make up each supertile ("None" is the gap in Gamma).
SUBSTITUTIONS = {
    "Gamma": ("Pi", "Delta", None, "Theta", "Sigma", "Xi", "Phi", "Gamma"),
    "Delta": ("Xi", "Delta", "Xi", "Phi", "Sigma", "Pi", "Phi", "Gamma"),
    "Theta": ("Psi", "Delta", "Pi", "Phi", "Sigma", "Pi", "Phi", "Gamma"),
    "Lambda": ("Psi", "Delta", "Xi", "Phi", "Sigma", "Pi", "Phi", "Gamma"),
    "Xi": ("Psi", "Delta", "Pi", "Phi", "Sigma", "Psi", "Phi", "Gamma"),
    "Pi": ("Psi", "Delta", "Xi", "Phi", "Sigma", "Psi", "Phi", "Gamma"),
    "Sigma": ("Xi", "Delta", "Xi", "Phi", "Sigma", "Pi", "Lambda", "Gamma"),
    "Phi": ("Psi", "Delta", "Psi", "Phi", "Sigma", "Pi", "Phi", "Gamma"),
    "Psi": ("Psi", "Delta", "Psi", "Phi", "Sigma", "Psi", "Phi", "Gamma"),
}


def build_system(points, iterations):
    """Returns (level_children, quad).

    level_children[k][label] lists (child_label, transform) pairs, where the
    children are level k-1 supertiles. Level 0 is the single tiles, with
    Gamma (the "mystic") being a pair of tiles, Gamma1 and Gamma2.
    """
    quad = [points[i] for i in (3, 5, 7, 11)]

    # Gamma2 sits at vertex 8 of Gamma1, rotated by 30 degrees.
    gamma2 = mul(translate(*points[8]), rot(30))
    base = {label: [] for label in SUBSTITUTIONS}
    base["Gamma"] = [("Gamma1", IDENTITY), ("Gamma2", gamma2)]
    levels = [base]

    for _ in range(iterations):
        # Place nine copies of the supertile (the "Delta" arrangement),
        # each joined to the previous by matching one quad vertex to another.
        angle = 0
        rotation = rot(0)
        transformations = [rotation]
        rotated_quad = quad
        for turn, src, dst in (
            (60, 3, 1),
            (0, 2, 0),
            (60, 3, 1),
            (60, 3, 1),
            (0, 2, 0),
            (60, 3, 1),
            (-120, 3, 3),
        ):
            if turn:
                angle += turn
                rotation = rot(angle)
                rotated_quad = [apply(rotation, q) for q in quad]
            sx, sy = apply(transformations[-1], quad[src])
            dx, dy = rotated_quad[dst]
            transformations.append(mul(translate(sx - dx, sy - dy), rotation))
        transformations = [mul(MIRROR, t) for t in transformations]

        quad = [
            apply(transformations[6], quad[2]),
            apply(transformations[5], quad[1]),
            apply(transformations[3], quad[2]),
            apply(transformations[0], quad[1]),
        ]
        levels.append(
            {
                label: [
                    (child, t)
                    for child, t in zip(subs, transformations)
                    if child is not None
                ]
                for label, subs in SUBSTITUTIONS.items()
            }
        )
    return levels, quad


def expand(levels, label, level, transform=IDENTITY):
    """Yields (tile_label, transform) for every single tile within a supertile."""
    if level < 0:
        yield label, transform
        return
    for child, t in levels[level][label] if level > 0 or label == "Gamma" else []:
        yield from expand(levels, child, level - 1, mul(transform, t))
    if level == 0 and label != "Gamma":
        yield label, transform


def tiling(edge):
    """All single tiles, as (label, transform), at the configured size."""
    points = spectre_points(edge)
    levels, _ = build_system(points, ITERATIONS)
    return points, list(expand(levels, "Delta", ITERATIONS))


def colour_index(transform):
    """0 for the 30-degree-aligned tiles, else 1-6 by 60-degree orientation."""
    angle = round(math.degrees(math.atan2(transform[2], transform[0])))
    if angle % 60 == 30:
        return 0
    return 1 + (angle % 360) // 60


def adjacency(polys):
    """For each tile, the set of tiles sharing an edge with it."""
    key = lambda p: (round(p[0] * 100), round(p[1] * 100))
    by_edge = {}
    for i, poly in enumerate(polys):
        for j in range(len(poly)):
            edge = frozenset((key(poly[j]), key(poly[(j + 1) % len(poly)])))
            by_edge.setdefault(edge, []).append(i)
    neighbours = [set() for _ in polys]
    for tiles_on_edge in by_edge.values():
        for i in tiles_on_edge:
            neighbours[i].update(j for j in tiles_on_edge if j != i)
    return neighbours


def kempe_free(i, neighbours, colour, used):
    """Frees a colour for tile `i` by swapping a Kempe chain; returns [colour].

    For colours a, b: take the a/b-coloured tiles connected to i's a-coloured
    neighbours. If that chain doesn't reach any of i's b-coloured neighbours,
    swapping a and b along it leaves i with no a-coloured neighbour.
    """
    for a in range(4):
        for b in range(a + 1, 4):
            starts = [j for j in neighbours[i] if colour.get(j) == a]
            targets = {j for j in neighbours[i] if colour.get(j) == b}
            chain, stack = set(starts), list(starts)
            while stack:
                for k in neighbours[stack.pop()]:
                    if colour.get(k) in (a, b) and k not in chain:
                        chain.add(k)
                        stack.append(k)
            if chain & targets:
                continue
            for k in chain:
                used[colour[k]] -= 1
                colour[k] = a + b - colour[k]
                used[colour[k]] += 1
            return [a]
    raise RuntimeError(f"tile {i} needs a fifth colour")


def four_colour(neighbours, skip):
    """Colours every tile not in `skip` with 0-3 so no two neighbours match.

    DSATUR: always colour the tile with the most distinctly-coloured
    neighbours next, preferring the least-used colour among those free.
    Raises if it gets stuck (it would need a fifth colour).
    """
    colour = {}
    used = [0] * 4
    todo = {i for i in range(len(neighbours)) if i not in skip}
    while todo:
        def saturation(i):
            return len({colour[j] for j in neighbours[i] if j in colour})

        i = max(todo, key=lambda i: (saturation(i), len(neighbours[i]), -i))
        taken = {colour[j] for j in neighbours[i] if j in colour}
        free = [c for c in range(4) if c not in taken]
        if not free:
            free = kempe_free(i, neighbours, colour, used)
        colour[i] = min(free, key=lambda c: used[c])
        used[colour[i]] += 1
        todo.remove(i)
    return colour


def colour_tiles(polys, orientation_colours):
    """Palette colour per tile: 0 stays as is, the rest are four-coloured."""
    white = {i for i, c in enumerate(orientation_colours) if c == 0}
    four = four_colour(adjacency(polys), white)
    return [0 if i in white else PALETTE_COLOURS[four[i]] for i in range(len(polys))]


def blanket_svg(colouring):
    points, tiles = tiling(EDGE_CM)
    polys = [[apply(t, p) for p in points] for _, t in tiles]
    orientation = [colour_index(t) for _, t in tiles]
    if colouring == "four":
        colours = colour_tiles(polys, orientation)
    else:
        colours = orientation

    # Centre the grid on the middle of the tiling.
    xs = [x for poly in polys for x, _ in poly]
    ys = [y for poly in polys for _, y in poly]
    ox = WIDTH_CM / 2 - (min(xs) + max(xs)) / 2
    oy = HEIGHT_CM / 2 - (min(ys) + max(ys)) / 2

    palette = fill_colours()
    fills, outline = [], []
    for poly, colour in zip(polys, colours):
        poly = [(x + ox, y + oy) for x, y in poly]
        px = [x for x, _ in poly]
        py = [y for _, y in poly]
        if max(px) < 0 or min(px) > WIDTH_CM or max(py) < 0 or min(py) > HEIGHT_CM:
            continue  # entirely off the blanket
        pts = " ".join(f"{x:.3f},{y:.3f}" for x, y in poly)
        fills.append(f'  <polygon points="{pts}" fill="{palette[colour]}"/>')
        outline.append("M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in poly) + "Z")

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


# colouring name -> output file
OUTPUTS = {"orientation": "blanket-svg.svg", "four": "blanket-4-svg.svg"}

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "colouring",
        nargs="?",
        choices=[*OUTPUTS, "both"],
        default="both",
        help="orientation: colour by tile rotation; four: four-colour the "
        "60-degree tiles; both (default): write both files",
    )
    args = parser.parse_args()
    out_dir = Path(__file__).resolve().parent.parent / "out" / "spectre"
    out_dir.mkdir(parents=True, exist_ok=True)
    for colouring in OUTPUTS if args.colouring == "both" else [args.colouring]:
        out = out_dir / OUTPUTS[colouring]
        out.write_text(blanket_svg(colouring))
        print(f"wrote {out}")
