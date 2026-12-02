#!/usr/bin/python3 -I
"""Turn an image into a logo for fastfetch (used by `greet add`).

Two styles:
  blocks (default, for photos): each cell is the '▀' half block, its
      foreground the top pixel and its background the bottom one, so a cell
      holds two truecolor pixels.
  --braille (for line art and drawings on a plain background): each cell is
      a Braille character holding a 2x4 grid of dots, drawn in the terminal's
      own text colour with no background. Dark lines become dots (--invert
      for light lines on dark); the image is trimmed to the drawing first.

  make-logo.py IMAGE OUT.ansi [--braille [--invert] [--threshold 0.25]]
               [--width 44] [--max-height 24]
               [--crop LEFT,TOP,RIGHT,BOTTOM] [--preview PREVIEW.png]
"""
import argparse

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

p = argparse.ArgumentParser()
p.add_argument("image")
p.add_argument("out")
p.add_argument("--width", type=int, default=44, help="width in terminal cells")
p.add_argument("--max-height", type=int, default=24, help="height cap in cells")
p.add_argument("--crop", help="pixel box to keep: left,top,right,bottom")
p.add_argument("--preview", help="also save an enlarged PNG of the result")
p.add_argument("--braille", action="store_true", help="dot line art instead of colour blocks")
p.add_argument("--invert", action="store_true", help="braille: light lines on a dark background")
p.add_argument("--threshold", type=float, default=0.25,
               help="braille: how much ink a dot's area needs to be drawn (lower = bolder)")
a = p.parse_args()

im = Image.open(a.image).convert("RGB")
if a.crop:
    im = im.crop(tuple(int(v) for v in a.crop.split(",")))


def braille():
    ink = ImageOps.grayscale(im)
    if not a.invert:
        ink = ImageOps.invert(ink)  # ink is bright from here on
    bbox = ink.point(lambda v: 255 if v > 96 else 0).getbbox()
    if bbox:
        pad = max(2, (bbox[2] - bbox[0]) // 100)
        ink = ink.crop((bbox[0] - pad, bbox[1] - pad, bbox[2] + pad, bbox[3] + pad))
    # A dot is ~1/2 cell wide and ~1/4 cell tall, so dots are about square:
    # rows = cols * (h / w) / 2, as for blocks.
    cols = a.width
    rows = round(cols * ink.height / ink.width / 2)
    if rows > a.max_height:
        rows = a.max_height
        cols = round(rows * 2 * ink.width / ink.height)
    # Thicken lines a little so thin strokes survive the shrink, then average.
    grow = max(3, (ink.width // (cols * 2)) // 2 * 2 + 1)
    ink = ink.filter(ImageFilter.MaxFilter(min(grow, 9)))
    dots = ink.resize((cols * 2, rows * 4), Image.BOX)
    px = dots.load()
    bits = ((0, 0, 0x01), (0, 1, 0x02), (0, 2, 0x04), (1, 0, 0x08),
            (1, 1, 0x10), (1, 2, 0x20), (0, 3, 0x40), (1, 3, 0x80))
    lines = []
    for r in range(rows):
        line = ""
        for c in range(cols):
            v = sum(b for dx, dy, b in bits if px[2 * c + dx, 4 * r + dy] > a.threshold * 255)
            line += chr(0x2800 + v) if v else " "
        lines.append(line.rstrip())
    while lines and not lines[-1]:
        lines.pop()
    if a.preview:
        dots.point(lambda v: 0 if v > a.threshold * 255 else 255).resize(
            (cols * 20, rows * 40), Image.NEAREST).save(a.preview)
    return lines, cols, len(lines)


if a.braille:
    lines, cols, rows = braille()
    with open(a.out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{a.out}: {cols}x{rows} cells (braille)")
    raise SystemExit
im = ImageEnhance.Color(im).enhance(1.25)
im = ImageEnhance.Contrast(im).enhance(1.15)

# A cell is about twice as tall as wide and holds 2 pixel rows, so pixels
# come out square: rows = cols * (h / w) / 2.
cols = a.width
rows = round(cols * im.height / im.width / 2)
if rows > a.max_height:
    rows = a.max_height
    cols = round(rows * 2 * im.width / im.height)
small = im.resize((cols, rows * 2), Image.LANCZOS)
if a.preview:
    small.resize((cols * 10, rows * 20), Image.NEAREST).save(a.preview)

px = small.load()
lines = []
for r in range(rows):
    cells = []
    for c in range(cols):
        t, b = px[c, 2 * r], px[c, 2 * r + 1]
        cells.append(f"\x1b[38;2;{t[0]};{t[1]};{t[2]}m\x1b[48;2;{b[0]};{b[1]};{b[2]}m▀")
    lines.append("".join(cells) + "\x1b[0m")
with open(a.out, "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"{a.out}: {cols}x{rows} cells")
