"""Colour palette for the blanket, and a swatch SVG showing it."""

import math
from pathlib import Path

WHITE = (255, 255, 255)
# Hue angles (OKLCH, degrees) for colours 1-6: six equal steps from green
# through cyan, blue and magenta to red (red is 29 degrees, i.e. 389 here).
HUES = tuple(round(142 + i * (389 - 142) / 5) % 360 for i in range(6))
# Equal perceptual lightness and chroma (OKLCH) gives equal-looking pastels.
PASTEL_LIGHTNESS = 0.87
PASTEL_CHROMA = 0.065
# Colour 0: a paler, creamier yellow than colour 1.
BASE_YELLOW = (0.95, 0.09, 100)  # OKLCH lightness, chroma, hue
OUTLINE = "#1a3366"  # dark blue
OUTLINE_OPACITY = 0.7
N_COLOURS = 7

# Diamond blanket: 5 colours, linearly interpolated, fill only (no outline).
DIAMOND_LIGHT = (0xDD, 0xDD, 0xFF)
DIAMOND_DARK = (0x22, 0x22, 0x66)
DIAMOND_N_COLOURS = 5

TILE_MM = 10  # 1cm
EDGE_MM = 0.3  # 0.3mm
MARGIN_MM = 5  # blank space around the swatches


def _hex(rgb):
    return "#%02x%02x%02x" % rgb


def _gradient(start, end, n):
    return [
        _hex(tuple(round(a + (b - a) * i / (n - 1)) for a, b in zip(start, end)))
        for i in range(n)
    ]


def _pastel(hue, lightness=None, chroma=None):
    """sRGB hex for an OKLCH colour of the given hue at the shared L and C."""
    h = math.radians(hue)
    L = PASTEL_LIGHTNESS if lightness is None else lightness
    C = PASTEL_CHROMA if chroma is None else chroma
    a, b = C * math.cos(h), C * math.sin(h)
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    lin = (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )
    rgb = tuple(
        12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in lin
    )
    assert all(-0.001 <= c <= 1.001 for c in rgb), (hue, rgb)  # in gamut
    return _hex(tuple(round(255 * min(1, max(0, c))) for c in rgb))


def fill_colours():
    """7 colours: pale yellow (0), then 6 hues of equal lightness/chroma."""
    L0, C0, H0 = BASE_YELLOW
    return [_pastel(H0, L0, C0)] + [_pastel(h) for h in HUES]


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
        f'<g fill="none" stroke="{OUTLINE}" stroke-width="{EDGE_MM}" opacity="{OUTLINE_OPACITY}">\n{edges}\n</g>\n'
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
