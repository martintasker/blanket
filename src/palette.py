"""Colour palette for the blanket, and a swatch SVG showing it."""

import colorsys
from pathlib import Path

WHITE = (255, 255, 255)
# Hues for colours 1-6: red, yellow, green, cyan, blue, magenta.
HUES = (0, 60, 120, 180, 240, 300)
PASTEL_LIGHTNESS = 0.88  # as the old blue colour 2 (#c1c1ff)
PASTEL_SATURATION = 1.0
# Yellow looks much lighter than the other hues at equal HSL lightness.
YELLOW_LIGHTNESS = 0.80
OUTLINE = "#000000"
N_COLOURS = 7

# Diamond blanket: 5 colours, linearly interpolated, fill only (no outline).
DIAMOND_LIGHT = (0xDD, 0xDD, 0xFF)
DIAMOND_DARK = (0x22, 0x22, 0x66)
DIAMOND_N_COLOURS = 5

TILE_MM = 30  # 3cm
EDGE_MM = 1  # 1mm
MARGIN_MM = 5  # blank space around the swatches


def _hex(rgb):
    return "#%02x%02x%02x" % rgb


def _gradient(start, end, n):
    return [
        _hex(tuple(round(a + (b - a) * i / (n - 1)) for a, b in zip(start, end)))
        for i in range(n)
    ]


def fill_colours():
    """7 colours: white (0), then 6 pastel hues of equal lightness/saturation."""
    pastels = [
        _hex(
            tuple(
                round(255 * v)
                for v in colorsys.hls_to_rgb(
                    h / 360,
                    YELLOW_LIGHTNESS if h == 60 else PASTEL_LIGHTNESS,
                    PASTEL_SATURATION,
                )
            )
        )
        for h in HUES
    ]
    return [_hex(WHITE)] + pastels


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
