import sys
from PIL import Image, ImageEnhance
src, out_ansi, out_png, cols, rows = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
box = tuple(int(v) for v in sys.argv[6].split(","))
im = Image.open(src).convert("RGB").crop(box)
im = ImageEnhance.Color(im).enhance(1.25)
im = ImageEnhance.Contrast(im).enhance(1.15)
small = im.resize((cols, rows * 2), Image.LANCZOS)
small.resize((cols * 10, rows * 20), Image.NEAREST).save(out_png)
px = small.load()
lines = []
for r in range(rows):
    line = []
    for c in range(cols):
        t, b = px[c, 2 * r], px[c, 2 * r + 1]
        line.append(f"\x1b[38;2;{t[0]};{t[1]};{t[2]}m\x1b[48;2;{b[0]};{b[1]};{b[2]}m▀")
    lines.append("".join(line) + "\x1b[0m")
open(out_ansi, "w").write("\n".join(lines) + "\n")
