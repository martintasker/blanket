"""Colour palette for the blanket, and a swatch SVG showing it."""

from pathlib import Path

WHITE = (255, 255, 255)
MID_BLUE = (0x44, 0x44, 0xFF)
OUTLINE = "#080822"
N_COLOURS = 7

# Diamond blanket: 5 colours, linearly interpolated, fill only (no outline).
DIAMOND_LIGHT = (0xDD, 0xDD, 0xFF)
DIAMOND_DARK = (0x22, 0x22, 0x66)
DIAMOND_N_COLOURS = 5

TILE_MM = 30  # 3cm
EDGE_MM = 2  # 2mm
MARGIN_MM = 5  # blank space around the swatches


def _hex(rgb):
    return "#%02x%02x%02x" % rgb


def _gradient(start, end, n):
    return [
        _hex(tuple(round(a + (b - a) * i / (n - 1)) for a, b in zip(start, end)))
        for i in range(n)
    ]


def fill_colours():
    """7 colours, linearly interpolated from white (0) to mid-blue (6)."""
    return _gradient(WHITE, MID_BLUE, N_COLOURS)


def diamond_colours():
    """5 colours, linearly interpolated from #ddf (0) to #226 (4)."""
    return _gradient(DIAMOND_LIGHT, DIAMOND_DARK, DIAMOND_N_COLOURS)


def palette_svg(colours=None, outline=True):
    colours = colours or fill_colours()
    width = len(colours) * TILE_MM + 2 * MARGIN_MM
    height = TILE_MM + 2 * MARGIN_MM
    tiles = "\n".join(
        f'  <rect x="{MARGIN_MM + i * TILE_MM}" y="{MARGIN_MM}" '
        f'width="{TILE_MM}" height="{TILE_MM}" fill="{c}"/>'
        for i, c in enumerate(colours)
    )
    # Edges are drawn after the fills so shared edges aren't half-covered
    # by the neighbouring tile's fill.
    edges = "\n".join(
        f'  <rect x="{MARGIN_MM + i * TILE_MM}" y="{MARGIN_MM}" '
        f'width="{TILE_MM}" height="{TILE_MM}"/>'
        for i in range(len(colours))
    )
    outlines = (
        f'<g fill="none" stroke="{OUTLINE}" stroke-width="{EDGE_MM}">\n{edges}\n</g>\n'
        if outline
        else ""
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}mm" height="{height}mm" viewBox="0 0 {width} {height}">\n'
        f"{tiles}\n"
        f"{outlines}</svg>\n"
    )


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "out" / "spectre" / "palette.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(palette_svg())
    print(f"wrote {out}")
    out = out.parent.parent / "diamond" / "palette.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(palette_svg(diamond_colours(), outline=False))
    print(f"wrote {out}")
