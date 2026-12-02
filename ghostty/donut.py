#!/usr/bin/python3 -I
"""Spinning ASCII donut, shown for a couple of seconds when Ghostty opens.

A port of Andy Sloane's donut.c with a truecolor gradient (Catppuccin
mauve -> blue -> teal, readable on Latte's light background). Any key skips it.
Run by hand with a duration in seconds: donut.py 10
"""
import math
import os
import select
import sys
import termios
import time
import tty

DURATION = float(sys.argv[1]) if len(sys.argv) > 1 else 2.2
FPS = 30
CHARS = ".,-~:;=!*#$@"
# Catppuccin Latte mauve, blue, teal
STOPS = [(136, 57, 239), (30, 102, 245), (23, 146, 153)]


def gradient(t):
    t = max(0.0, min(1.0, t)) * (len(STOPS) - 1)
    i = min(int(t), len(STOPS) - 2)
    f = t - i
    a, b = STOPS[i], STOPS[i + 1]
    return tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))


def frame(A, B, w, h):
    out = [" "] * (w * h)
    zbuf = [0.0] * (w * h)
    cA, sA, cB, sB = math.cos(A), math.sin(A), math.cos(B), math.sin(B)
    K2 = 5.0
    K1 = h * K2 * 3 / (8 * 3)  # fit the donut to the frame height
    theta = 0.0
    while theta < 2 * math.pi:
        ct, st = math.cos(theta), math.sin(theta)
        phi = 0.0
        while phi < 2 * math.pi:
            cp, sp = math.cos(phi), math.sin(phi)
            cx = 2 + ct  # R2 + R1*cos(theta), R1=1, R2=2
            x = cx * (cB * cp + sA * sB * sp) - st * cA * sB
            y = cx * (sB * cp - sA * cB * sp) + st * cA * cB
            z = K2 + cA * cx * sp + st * sA
            ooz = 1 / z
            xp = int(w / 2 + 2 * K1 * ooz * x)  # x2: terminal cells are tall
            yp = int(h / 2 - K1 * ooz * y)
            lum = cp * ct * sB - cA * ct * sp - sA * st + cB * (cA * st - ct * sA * sp)
            if 0 <= xp < w and 0 <= yp < h and lum > 0:
                idx = xp + w * yp
                if ooz > zbuf[idx]:
                    zbuf[idx] = ooz
                    level = min(int(lum * 8), len(CHARS) - 1)
                    r, g, b = gradient(xp / w * 0.6 + yp / h * 0.4)
                    out[idx] = f"\x1b[38;2;{r};{g};{b}m{CHARS[level]}"
            phi += 0.04
        theta += 0.12
    return "\n".join("".join(out[row * w:(row + 1) * w]) for row in range(h))


def main():
    if not sys.stdout.isatty() or not sys.stdin.isatty():
        return
    cols, rows = os.get_terminal_size()
    w, h = min(cols, 80), min(rows - 2, 24)
    if w < 30 or h < 12:
        return
    pad = " " * ((cols - w) // 2)
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    sys.stdout.write("\x1b[?25l\x1b[2J")  # hide cursor, clear
    try:
        tty.setcbreak(fd)
        A, B = 1.0, 1.0
        end = time.monotonic() + DURATION
        top = max(0, (rows - h) // 2)
        while time.monotonic() < end:
            start = time.monotonic()
            art = frame(A, B, w, h)
            sys.stdout.write(f"\x1b[{top + 1};1H" + "\n".join(pad + line for line in art.split("\n")) + "\x1b[0m")
            sys.stdout.flush()
            A += 0.07
            B += 0.03
            wait = max(0.0, 1 / FPS - (time.monotonic() - start))
            if select.select([sys.stdin], [], [], wait)[0]:
                os.read(fd, 64)  # a key skips the intro
                break
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
        sys.stdout.write("\x1b[0m\x1b[2J\x1b[H\x1b[?25h")  # reset, clear, show cursor
        sys.stdout.flush()


if __name__ == "__main__":
    main()
