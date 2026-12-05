import math
import os
import struct
import zlib

os.makedirs("icons", exist_ok=True)


def write_png(path, width, height, pixel_fn):
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            r, g, b, a = pixel_fn(x, y, width, height)
            raw.extend((r, g, b, a))

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def blend(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def icon_pixel(x, y, w, h, maskable=False):
    nx = (x + 0.5) / w
    ny = (y + 0.5) / h
    t = min(1.0, max(0.0, 0.25 * nx + 0.85 * ny))
    bg = blend((15, 39, 86), (42, 133, 214), t)

    scale = 0.78 if maskable else 0.92
    cx = (nx - 0.5) / scale + 0.5
    cy = (ny - 0.5) / scale + 0.5

    d_sun = math.hypot(cx - 0.37, cy - 0.36)
    sun_col = (255, 209, 102)
    glow = max(0.0, 1.0 - d_sun / 0.34) * 0.28
    col = blend(bg, sun_col, glow)
    sun_alpha = 1.0 - smoothstep(0.16, 0.175, d_sun)
    col = blend(col, sun_col, sun_alpha)

    d1 = math.hypot(cx - 0.43, cy - 0.55) - 0.125
    d2 = math.hypot(cx - 0.56, cy - 0.49) - 0.155
    d3 = math.hypot(cx - 0.69, cy - 0.57) - 0.115
    rx = max(abs(cx - 0.56) - 0.135, 0.0)
    ry = max(abs(cy - 0.595) - 0.085, 0.0)
    d_rect = math.hypot(rx, ry) - 0.02
    d_cloud = min(d1, d2, d3, d_rect)
    cloud_alpha = 1.0 - smoothstep(-0.008, 0.008, d_cloud)
    col = blend(col, (245, 249, 255), cloud_alpha)

    return (col[0], col[1], col[2], 255)


if __name__ == "__main__":
    targets = [
        ("icons/icon-192.png", 192, False),
        ("icons/icon-512.png", 512, False),
        ("icons/icon-512-maskable.png", 512, True),
        ("icons/apple-touch-icon.png", 180, False),
    ]
    for path, size, maskable in targets:
        if not os.path.exists(path):
            write_png(path, size, size, lambda x, y, w, h, m=maskable: icon_pixel(x, y, w, h, m))
            print(f"Generated {path}")
