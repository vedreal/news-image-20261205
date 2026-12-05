#!/usr/bin/env python3
"""news-image-20261205: compose the 5 December 2026 world-news image.

Reads the repo-held hero artwork (assets/hero.jpg, AI-generated, no text),
draws the date header and four verified story rows with PIL, and writes
one deterministic 1024x1024 PNG to /output/entry.png.

Stories, verified 5 Dec 2026 from Reuters, AP, WSJ and Indian press:
 1. US jobs shock: nonfarm payrolls -6,000 in November vs +90,000
    expected; unemployment 4.0% (lowest since Jan 2025); Fed decides 9 Dec.
 2. Sarov blast: explosion at Russia's nuclear arms centre kills 5;
    a gunpowder charge self-detonated; no radiation, officials say.
 3. RBI hikes: repo rate +50bp to 6.00% (from 5.50%); CPI 6.09%.
 4. King Charles: Dumfries House Principles, 10 rules for AI;
    "little time to lose".
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (30, 42, 68)
CREAM = (247, 241, 227)
RED = (176, 58, 46)
GOLD = (201, 162, 39)
GREY = (88, 94, 108)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# (tag, headline, sub-line)
STORIES = [
    ("JOBS", "US loses 6,000 jobs; rate falls to 4.0%",
     "Payrolls fell vs +90,000 expected; Fed decides 9 Dec."),
    ("RUSSIA", "Blast at nuclear arms centre kills 5",
     "Gunpowder charge detonated at Sarov; no radiation."),
    ("INDIA", "RBI lifts repo rate to 6%",
     "50-point rise as inflation tops 6%; loans costlier."),
    ("AI", "King Charles sets out 10 rules for AI",
     "Tech giants back human control: 'little time to lose'."),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def draw_chip(draw, x, y, text, f):
    """Red rounded tag chip; returns the x where the headline starts."""
    tw = draw.textlength(text, font=f)
    pad = 16
    w = int(tw) + 2 * pad
    h = 42
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=RED)
    draw.text((x + pad, y + 8), text, font=f, fill=CREAM)
    return x + w + 16


def main():
    base = Path(__file__).resolve().parent
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"

    canvas = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(canvas)

    # Header: the day, big and unmistakable.
    draw.text((40, 14), "5 DECEMBER 2026", font=font(FONT_BOLD, 66), fill=CREAM)
    draw.text((42, 92), "THE WORLD IN ONE DAY", font=font(FONT_BOLD, 27), fill=GOLD)
    draw.rectangle([0, 128, W, 134], fill=RED)  # red rule under the header

    # Hero artwork: the repo-held image, cropped to the band.
    hero = Image.open(base / "assets" / "hero.jpg").convert("RGB")
    hero = hero.resize((W, 341), Image.LANCZOS)
    canvas.paste(hero, (0, 134))

    # Four story rows on cream.
    row_y = 475
    row_h = 137
    f_tag = font(FONT_BOLD, 24)
    f_head = font(FONT_BOLD, 36)
    f_sub = font(FONT, 24)
    for i, (tag, head, sub) in enumerate(STORIES):
        y = row_y + i * row_h
        draw.rectangle([0, y, W, y + row_h], fill=CREAM)
        if i:
            draw.line([0, y, W, y], fill=NAVY, width=2)
        hx = draw_chip(draw, 36, y + 16, tag, f_tag)
        draw.text((hx, y + 18), head, font=f_head, fill=NAVY)
        draw.text((36, y + 76), sub, font=f_sub, fill=GREY)

    canvas.save(out_path, "PNG", optimize=True)

    # Self-check: the kit's gate (whole PNG, at most 1024x1024, at most 1 MiB).
    import hashlib

    data = out_path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert len(data) <= 1048576, f"over 1 MiB: {len(data)}"
    with Image.open(out_path) as check:
        assert check.size == (W, H), f"wrong size: {check.size}"
    print("wrote", out_path, len(data), "bytes, sha256",
          hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
