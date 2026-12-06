#!/usr/bin/env python3
"""
xingheguangming (星河光明, "Star River Light") — a zero-dependency starfield renderer.

Generates a PNG night-sky image — a soft nebula wash with hundreds of stars of
varying brightness and colour temperature — using nothing but the Python
standard library (the PNG encoder is built on zlib/struct).

Usage:
    python3 starfield.py                      # writes starfield.png (1280x720)
    python3 starfield.py -o sky.png --seed 7 --stars 900 --width 1920 --height 1080
"""

import argparse
import math
import random
import struct
import zlib


# ---------------------------------------------------------------- PNG writer
def write_png(path, width, height, rgb):
    """Write an 8-bit RGB PNG. `rgb` is a bytearray of width*height*3 bytes."""
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter type 0 (None) for every scanline
        raw += rgb[y * stride:(y + 1) * stride]

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ------------------------------------------------------------------- helpers
def add_pixel(buf, width, height, x, y, r, g, b):
    if 0 <= x < width and 0 <= y < height:
        i = (y * width + x) * 3
        buf[i] = min(255, buf[i] + r)
        buf[i + 1] = min(255, buf[i + 1] + g)
        buf[i + 2] = min(255, buf[i + 2] + b)


def nebula(buf, width, height, rng):
    """Layer a few soft, tinted radial glows at quarter resolution."""
    qw, qh = max(2, width // 4), max(2, height // 4)
    layer = [0.0] * (qw * qh * 3)
    tints = [(38, 52, 110), (72, 40, 104), (16, 70, 84), (90, 60, 120)]
    for _ in range(7):
        cx, cy = rng.uniform(0, qw), rng.uniform(0, qh)
        radius = rng.uniform(qw * 0.15, qw * 0.45)
        tint = rng.choice(tints)
        strength = rng.uniform(0.35, 0.8)
        x0, x1 = max(0, int(cx - radius)), min(qw, int(cx + radius) + 1)
        y0, y1 = max(0, int(cy - radius)), min(qh, int(cy + radius) + 1)
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                d = math.hypot(xx - cx, yy - cy) / radius
                if d < 1.0:
                    fall = (1.0 - d) ** 2 * strength
                    i = (yy * qw + xx) * 3
                    layer[i] += tint[0] * fall
                    layer[i + 1] += tint[1] * fall
                    layer[i + 2] += tint[2] * fall
    # upsample (nearest) into the main buffer
    for y in range(height):
        qy = y // 4
        for x in range(width):
            qi = (qy * qw + (x // 4)) * 3
            i = (y * width + x) * 3
            buf[i] = min(255, buf[i] + int(layer[qi]))
            buf[i + 1] = min(255, buf[i + 1] + int(layer[qi + 1]))
            buf[i + 2] = min(255, buf[i + 2] + int(layer[qi + 2]))


def stars(buf, width, height, count, rng):
    """Draw stars: many dim, few bright; the brightest get a cross sparkle."""
    palette = [(255, 255, 255), (200, 215, 255), (255, 240, 214), (175, 200, 255)]
    for _ in range(count):
        x, y = rng.uniform(0, width - 1), rng.uniform(0, height - 1)
        # brightness follows a steep curve: most stars are faint
        b = rng.random() ** 3
        peak = 40 + int(b * 215)
        tint = rng.choice(palette)
        r = int(tint[0] * peak / 255)
        g = int(tint[1] * peak / 255)
        bl = int(tint[2] * peak / 255)
        radius = 1 if b < 0.75 else (2 if b < 0.95 else 3)
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                d = math.hypot(dx, dy)
                if d <= radius:
                    f = (1.0 - d / (radius + 0.5)) ** 2
                    add_pixel(buf, width, height, int(x) + dx, int(y) + dy,
                              int(r * f), int(g * f), int(bl * f))
        if b > 0.97:  # diffraction-style cross on the very brightest
            for k in range(1, 6):
                f = (1.0 - k / 6.0) * 0.5
                add_pixel(buf, width, height, int(x) + k, int(y), int(r * f), int(g * f), int(bl * f))
                add_pixel(buf, width, height, int(x) - k, int(y), int(r * f), int(g * f), int(bl * f))
                add_pixel(buf, width, height, int(x), int(y) + k, int(r * f), int(g * f), int(bl * f))
                add_pixel(buf, width, height, int(x), int(y) - k, int(r * f), int(g * f), int(bl * f))


def render(width, height, star_count, seed):
    rng = random.Random(seed)
    buf = bytearray(width * height * 3)
    # deep-space base gradient (near-black blue, slightly lighter at the bottom)
    for y in range(height):
        base = 4 + int(6 * y / max(1, height - 1))
        for x in range(width):
            i = (y * width + x) * 3
            buf[i], buf[i + 1], buf[i + 2] = base // 2, base // 2, base + 4
    nebula(buf, width, height, rng)
    stars(buf, width, height, star_count, rng)
    return buf


def main():
    p = argparse.ArgumentParser(description="Render a starfield PNG (stdlib only).")
    p.add_argument("-o", "--output", default="starfield.png")
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--height", type=int, default=720)
    p.add_argument("--stars", type=int, default=900)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    buf = render(args.width, args.height, args.stars, args.seed)
    write_png(args.output, args.width, args.height, buf)
    print(f"wrote {args.output} ({args.width}x{args.height}, {args.stars} stars, seed {args.seed})")


if __name__ == "__main__":
    main()
