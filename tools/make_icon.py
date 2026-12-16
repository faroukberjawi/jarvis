r"""Draws jarvis.ico (a dot sphere, blue -> purple -> pink on black) in plain Python.

Run from the project folder:  .venv\Scripts\python tools\make_icon.py
No extra packages needed. Makes 64x64, 32x32 and 16x16 images in one .ico file.
"""
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLUE, PURPLE, PINK = (64, 115, 255), (158, 82, 255), (255, 84, 158)
N_DOTS = 300
SS = 4  # draw 4x bigger, then shrink: smooth dot edges


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def colour(t):
    """t from 0 (blue) through 0.5 (purple) to 1 (pink)."""
    return mix(BLUE, PURPLE, t * 2) if t < 0.5 else mix(PURPLE, PINK, (t - 0.5) * 2)


def sphere_dots():
    """Fibonacci sphere points, front half only (z > 0 faces the viewer)."""
    golden = math.pi * (3 - math.sqrt(5))
    pts = []
    for i in range(N_DOTS * 2):
        y = 1 - (i + 0.5) / (N_DOTS * 2) * 2
        r = math.sqrt(1 - y * y)
        x, z = math.cos(golden * i) * r, math.sin(golden * i) * r
        if z > 0:
            pts.append((x, y, z))
    return pts


def draw(size):
    big = size * SS
    img = [[(0.0, 0.0, 0.0)] * big for _ in range(big)]
    radius = big * 0.42
    dot_r = max(big * 0.022, SS * 0.9)
    for x, y, z in sorted(sphere_dots(), key=lambda p: p[2]):
        cx, cy = big / 2 + x * radius, big / 2 - y * radius
        t = min(1, max(0, (x + y) / 2.4 + 0.5))  # left/bottom blue, right/top pink
        bright = 0.35 + 0.65 * z  # dots facing us are brighter
        c = tuple(v * bright for v in colour(t))
        rr = dot_r * (0.6 + 0.4 * z)
        for py in range(int(cy - rr), int(cy + rr) + 1):
            for px in range(int(cx - rr), int(cx + rr) + 1):
                if 0 <= px < big and 0 <= py < big and (px - cx) ** 2 + (py - cy) ** 2 <= rr * rr:
                    img[py][px] = c
    # shrink: average each SSxSS block
    out = []
    for y in range(size):
        row = []
        for x in range(size):
            acc = [0.0, 0.0, 0.0]
            for dy in range(SS):
                for dx in range(SS):
                    p = img[y * SS + dy][x * SS + dx]
                    for k in range(3):
                        acc[k] += p[k]
            row.append(tuple(int(round(v / (SS * SS))) for v in acc))
        out.append(row)
    return out


def bmp_entry(pixels):
    """32-bit BMP (as stored inside .ico) with an all-opaque AND mask."""
    size = len(pixels)
    header = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    data = bytearray()
    for row in reversed(pixels):  # BMP rows go bottom to top
        for r, g, b in row:
            data += bytes((b, g, r, 255))
    mask_row = ((size + 31) // 32) * 4
    data += bytes(mask_row * size)
    return header + bytes(data)


def main():
    sizes = [64, 32, 16]
    images = [bmp_entry(draw(s)) for s in sizes]
    out = bytearray(struct.pack("<HHH", 0, 1, len(images)))
    offset = 6 + 16 * len(images)
    for s, img in zip(sizes, images):
        out += struct.pack("<BBBBHHII", s, s, 0, 0, 1, 32, len(img), offset)
        offset += len(img)
    for img in images:
        out += img
    path = ROOT / "jarvis.ico"
    path.write_bytes(out)
    print(f"Saved {path} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
