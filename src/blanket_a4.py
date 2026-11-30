"""Crop the centre of the blanket bitmap to a landscape A4 PDF, at true scale.

The bitmap is 40 pixels per cm, so the PDF is written at 40 px/cm
(101.6 dpi) and prints with 1cm of blanket covering 1cm of paper.
Needs Pillow.
"""

from pathlib import Path

from PIL import Image

PX_PER_CM = 40
A4_LONG_CM = 29.7
A4_SHORT_CM = 21
DPI = PX_PER_CM * 2.54

OUT = Path(__file__).resolve().parent.parent / "out"


def a4_crop(src, pdf_path):
    img = Image.open(src).convert("RGB")
    w = round(A4_LONG_CM * PX_PER_CM)
    h = round(A4_SHORT_CM * PX_PER_CM)
    left = (img.width - w) // 2
    top = (img.height - h) // 2
    img.crop((left, top, left + w, top + h)).save(pdf_path, "PDF", resolution=DPI)


if __name__ == "__main__":
    out = OUT / "spectre" / "blanket-a4.pdf"
    a4_crop(OUT / "spectre" / "blanket-bitmap.jpeg", out)
    print(f"wrote {out}")
