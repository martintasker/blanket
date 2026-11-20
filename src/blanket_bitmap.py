"""Render the blanket SVGs onto a 4000x3000 bitmap (JPEG).

Needs cairosvg and Pillow.
"""

import io
from pathlib import Path

import cairosvg
from PIL import Image

WIDTH_PX = 4000
HEIGHT_PX = 3000
JPEG_QUALITY = 95

OUT = Path(__file__).resolve().parent.parent / "out"

# SVG -> bitmap
FILES = {
    "spectre/blanket-svg.svg": "spectre/blanket-bitmap.jpeg",
    "spectre/blanket-4-svg.svg": "spectre/blanket-4-bitmap.jpeg",
    "diamond/blanket-svg.svg": "diamond/blanket-bitmap.jpeg",
}


def render(svg_path, jpeg_path):
    png = cairosvg.svg2png(
        url=str(svg_path),
        output_width=WIDTH_PX,
        output_height=HEIGHT_PX,
        background_color="white",
    )
    Image.open(io.BytesIO(png)).convert("RGB").save(jpeg_path, quality=JPEG_QUALITY)


if __name__ == "__main__":
    for svg, jpeg in FILES.items():
        render(OUT / svg, OUT / jpeg)
        print(f"wrote {OUT / jpeg}")
