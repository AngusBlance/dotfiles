#!/usr/bin/python3 -I
"""Turn an image into a colour logo for fastfetch (used by `greet add`).

Each terminal cell is the '▀' half block: its foreground colour is the top
pixel and its background the bottom one, so a cell holds two pixels. Uses
truecolor, so it shows on light and dark themes alike.

  make-logo.py IMAGE OUT.ansi [--width 44] [--max-height 24]
               [--crop LEFT,TOP,RIGHT,BOTTOM] [--preview PREVIEW.png]
"""
import argparse

from PIL import Image, ImageEnhance

p = argparse.ArgumentParser()
p.add_argument("image")
p.add_argument("out")
p.add_argument("--width", type=int, default=44, help="width in terminal cells")
p.add_argument("--max-height", type=int, default=24, help="height cap in cells")
p.add_argument("--crop", help="pixel box to keep: left,top,right,bottom")
p.add_argument("--preview", help="also save an enlarged PNG of the result")
a = p.parse_args()

im = Image.open(a.image).convert("RGB")
if a.crop:
    im = im.crop(tuple(int(v) for v in a.crop.split(",")))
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
