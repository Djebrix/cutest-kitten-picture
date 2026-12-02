#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown - a tiny grey kitten curled in a teacup.

Stdlib only. Deterministic pure-Python rasteriser: no network, no external
images, no PIL. Writes a 1024x1024 PNG to $ENTRY_OUTPUT_DIR/entry.png
(default /output/entry.png). Byte-identical across runs.
"""
import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- canvas
canvas = bytearray(W * H * 3)


def _clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def _lerp(a, b, t):
    return int(a + (b - a) * t + 0.5)


def _mix(c1, c2, t):
    return (_lerp(c1[0], c2[0], t), _lerp(c1[1], c2[1], t), _lerp(c1[2], c2[2], t))


def set_px(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i] = col[0]
        canvas[i + 1] = col[1]
        canvas[i + 2] = col[2]


def blend_px(x, y, col, alpha):
    """alpha 0..255 over existing pixel."""
    if alpha <= 0 or not (0 <= x < W and 0 <= y < H):
        return
    i = (y * W + x) * 3
    if alpha >= 255:
        canvas[i] = col[0]
        canvas[i + 1] = col[1]
        canvas[i + 2] = col[2]
        return
    inv = 255 - alpha
    canvas[i] = (col[0] * alpha + canvas[i] * inv) // 255
    canvas[i + 1] = (col[1] * alpha + canvas[i + 1] * inv) // 255
    canvas[i + 2] = (col[2] * alpha + canvas[i + 2] * inv) // 255


def fill_row(y, x0, x1, col, alpha=255):
    if y < 0 or y >= H:
        return
    x0 = _clamp(x0, 0, W - 1)
    x1 = _clamp(x1, 0, W - 1)
    if x1 < x0:
        return
    if alpha >= 255:
        base = y * W * 3
        row = bytes(col) * (x1 - x0 + 1)
        canvas[base + x0 * 3: base + (x1 + 1) * 3] = row
    else:
        for x in range(x0, x1 + 1):
            blend_px(x, y, col, alpha)


def ellipse(cx, cy, rx, ry, col, alpha=255):
    if rx <= 0 or ry <= 0:
        return
    for dy in range(-ry, ry + 1):
        t = dy / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - t * t)) + 0.5)
        fill_row(cy + dy, cx - dx, cx + dx, col, alpha)


def circle(cx, cy, r, col, alpha=255):
    ellipse(cx, cy, r, r, col, alpha)


def polygon(points, col, alpha=255):
    """Scanline fill of a simple polygon (list of (x, y))."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        xs = []
        n = len(points)
        for k in range(n):
            x1, y1 = points[k]
            x2, y2 = points[(k + 1) % n]
            if y1 == y2:
                continue
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        if len(xs) < 2:
            continue
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            fill_row(y, int(xs[j] + 0.5), int(xs[j + 1] + 0.5), col, alpha)


def thick_line(x0, y0, x1, y1, col, width=3, alpha=255):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5) + 1
    r = max(1, width // 2)
    for s in range(steps + 1):
        t = s / steps if steps else 0
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), r, col, alpha)


def curve(points, col, width=3, alpha=255):
    for a, b in zip(points, points[1:]):
        thick_line(a[0], a[1], b[0], b[1], col, width, alpha)


def hash2(x, y, seed=0):
    """Deterministic integer hash -> float in [0, 1)."""
    h = (x * 374761393 + y * 668265263 + seed * 974634211) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return (h & 0xFFFFFF) / float(0x1000000)


# ---------------------------------------------------------------- scene
def draw_background():
    # Warm morning wall: cream -> honey gradient.
    top = (255, 243, 218)
    mid = (252, 224, 178)
    bot = (244, 196, 138)
    for y in range(H):
        if y < 560:
            t = y / 560.0
            col = _mix(top, mid, t)
        else:
            t = (y - 560) / 464.0
            col = _mix(mid, bot, t)
        fill_row(y, 0, W - 1, col)
    # Soft sun glow, upper left.
    for r, a in ((420, 26), (330, 30), (240, 34), (150, 40)):
        ellipse(210, 150, r, r, (255, 250, 225), a)
    # Gentle bokeh dots, warm and faint.
    for (bx, by, br, a) in ((850, 180, 34, 28), (905, 300, 22, 24),
                            (120, 420, 26, 22), (880, 480, 18, 20),
                            (90, 180, 16, 20)):
        circle(bx, by, br, (255, 236, 190), a)
    # Soft vignette corners.
    for (vx, vy, vr) in ((0, 0, 260), (1024, 0, 260), (0, 1024, 300), (1024, 1024, 300)):
        ellipse(vx, vy, vr, vr, (214, 150, 92), 18)


def draw_table():
    # Wooden table, bottom third, with plank seams and warm sheen.
    for y in range(768, H):
        t = (y - 768) / 256.0
        col = _mix((176, 118, 66), (138, 88, 44), t)
        fill_row(y, 0, W - 1, col)
    fill_row(768, 0, W - 1, (120, 76, 38))
    for y in (768, 770):
        fill_row(y, 0, W - 1, (96, 60, 30))
    for x in (300, 700):
        for y in range(772, H):
            blend_px(x, y, (110, 70, 36), 70)
            blend_px(x + 1, y, (110, 70, 36), 40)
    # Warm light pool on the table under the cup.
    ellipse(512, 930, 380, 62, (255, 214, 140), 30)
    # Soft shadow under the saucer.
    ellipse(512, 928, 310, 44, (90, 55, 25), 70)


def draw_yarn_and_flowers():
    # Small coral yarn ball, left of the saucer, fully visible.
    circle(128, 918, 50, (232, 112, 96))
    for k in range(7):
        a0 = k * math.pi / 3.4
        pts = []
        for s in range(13):
            a = a0 + s * 0.28
            pts.append((int(128 + 45 * math.cos(a)),
                        int(918 + 26 * math.sin(a) + (s - 6) * 1.2)))
        curve(pts, (190, 70, 60), 3, 150)
    # Loose yarn tail curling toward the saucer.
    pts = [(172, 934), (210, 946), (240, 936)]
    curve(pts, (232, 112, 96), 4, 220)
    # Tiny daisies, right, on the table.
    for (fx, fy) in ((872, 896), (916, 922), (838, 934)):
        for k in range(6):
            a = k * math.pi / 3.0
            circle(int(fx + 11 * math.cos(a)), int(fy + 11 * math.sin(a)), 7,
                   (255, 250, 235))
        circle(fx, fy, 7, (250, 190, 60))


def draw_cup():
    # Saucer (narrower now, so the yarn ball and daisies show beside it).
    ellipse(512, 884, 310, 62, (246, 236, 222))
    ellipse(512, 878, 310, 58, (255, 251, 242))
    ellipse(512, 878, 262, 44, (228, 214, 196), 45)
    # Cup body: tapered, slightly flared, white porcelain with a blush band.
    polygon([(312, 640), (712, 640), (676, 852), (348, 852)], (250, 244, 232))
    ellipse(512, 852, 164, 34, (238, 230, 216))
    ellipse(512, 640, 200, 52, (244, 236, 224))
    # Blush pink band + tiny hearts on the cup.
    polygon([(322, 700), (702, 700), (692, 752), (332, 752)], (248, 196, 190), 210)
    for hx in (400, 512, 624):
        circle(hx - 8, 722, 8, (226, 120, 128), 220)
        circle(hx + 8, 722, 8, (226, 120, 128), 220)
        polygon([(hx - 15, 726), (hx + 15, 726), (hx, 746)], (226, 120, 128), 220)
    # Handle, right side.
    for a in range(0, 181, 6):
        ang = math.radians(a - 90)
        x = int(712 + 62 * math.cos(ang))
        y = int(748 + 78 * math.sin(ang))
        circle(x, y, 15, (250, 244, 232))
    for a in range(0, 181, 6):
        ang = math.radians(a - 90)
        x = int(712 + 62 * math.cos(ang))
        y = int(748 + 78 * math.sin(ang))
        circle(x, y, 6, (238, 228, 212))
    # Rim (back rim, drawn before the kitten).
    ellipse(512, 640, 200, 52, (255, 252, 244))
    ellipse(512, 640, 178, 42, (196, 170, 140), 110)


def draw_kitten():
    grey = (168, 172, 184)
    grey_dark = (132, 136, 150)
    grey_light = (198, 202, 212)
    # Ears, peeking above the head.
    polygon([(372, 470), (398, 352), (462, 448)], grey_dark)
    polygon([(652, 470), (626, 352), (562, 448)], grey_dark)
    polygon([(388, 448), (404, 384), (440, 436)], (232, 150, 158))
    polygon([(636, 448), (620, 384), (584, 436)], (232, 150, 158))
    # Fluffy cheek tufts.
    for (tx, ty, tr) in ((338, 560, 46), (352, 612, 38), (686, 560, 46), (672, 612, 38)):
        circle(tx, ty, tr, grey, 230)
    # Head: big round face, large in frame.
    ellipse(512, 556, 192, 178, grey)
    # Forehead shading + lighter muzzle.
    ellipse(512, 500, 150, 96, grey_light, 70)
    ellipse(512, 640, 128, 84, (214, 218, 226))
    ellipse(512, 648, 96, 58, (228, 230, 234))
    # Tabby stripes on forehead (soft, few).
    for (sx, sy, ex, ey) in ((470, 392, 478, 432), (512, 386, 512, 428),
                             (554, 392, 546, 432)):
        thick_line(sx, sy, ex, ey, grey_dark, 7, 150)
    # Fur texture: deterministic speckles inside the head.
    for y in range(390, 730):
        for x in range(330, 695):
            dx = (x - 512) / 192.0
            dy = (y - 556) / 178.0
            if dx * dx + dy * dy > 0.92:
                continue
            h = hash2(x, y, 7)
            if h < 0.055:
                blend_px(x, y, grey_dark, 70)
            elif h > 0.965:
                blend_px(x, y, (226, 230, 238), 80)
    # Soft fur edge strokes around the head rim (short, faint).
    for k in range(32):
        a = k * math.pi * 2 / 32.0
        x0 = int(512 + 188 * math.cos(a))
        y0 = int(556 + 174 * math.sin(a))
        x1 = int(512 + 197 * math.cos(a))
        y1 = int(556 + 183 * math.sin(a))
        thick_line(x0, y0, x1, y1, grey_dark, 3, 45)
    # Eyes: huge, amber, looking up at the viewer, pleading and warm.
    for (ex, ey) in ((438, 540), (586, 540)):
        circle(ex, ey, 52, (255, 255, 255))
        circle(ex, ey, 42, (196, 128, 52))
        circle(ex, ey, 42, (222, 158, 62), 90)
        circle(ex, ey, 24, (58, 38, 20))
        circle(ex - 2, ey - 2, 12, (20, 12, 8))
        circle(ex - 14, ey - 16, 12, (255, 255, 255))
        circle(ex + 12, ey + 12, 5, (255, 255, 255), 200)
        # Lower lid warmth.
        ellipse(ex, ey + 46, 44, 12, (240, 200, 170), 60)
    # Eye rims.
    for (ex, ey) in ((438, 540), (586, 540)):
        for k in range(28):
            a = math.pi * 1.08 + k * math.pi * 0.84 / 27.0
            circle(int(ex + 52 * math.cos(a)), int(ey + 52 * math.sin(a)), 3,
                   grey_dark, 160)
    # Blush.
    ellipse(392, 620, 30, 16, (244, 150, 150), 110)
    ellipse(632, 620, 30, 16, (244, 150, 150), 110)
    # Nose + mouth.
    polygon([(496, 606), (528, 606), (512, 624)], (228, 110, 122))
    polygon([(494, 604), (530, 604), (512, 622)], (240, 130, 140))
    thick_line(512, 624, 512, 642, (120, 90, 90), 3, 200)
    thick_line(512, 642, 492, 654, (120, 90, 90), 3, 200)
    thick_line(512, 642, 532, 654, (120, 90, 90), 3, 200)
    # Whiskers, fine, light, kept short so they stay off the muzzle.
    for (wx0, wy0, wx1, wy1) in ((380, 612, 318, 590), (382, 628, 322, 626),
                                 (384, 644, 326, 658), (644, 612, 706, 590),
                                 (642, 628, 702, 626), (640, 644, 698, 658)):
        thick_line(wx0, wy0, wx1, wy1, (245, 240, 230), 2, 170)
    # Paws gripping the cup rim at the sides, clear of the face.
    for (px, py) in ((336, 668), (688, 668)):
        ellipse(px, py, 40, 28, grey)
        ellipse(px, py - 4, 40, 24, grey_light, 70)
        for dx in (-16, 0, 16):
            thick_line(px + dx, py + 10, px + dx, py + 22, grey_dark, 2, 130)
    # Tail curled on the saucer, right of the cup (not a stick at the rim).
    pts = []
    for s in range(25):
        t = s / 24.0
        pts.append((int(700 + t * 118 + 14 * math.sin(t * 2.6)),
                    int(846 + t * 30 - 26 * math.sin(t * 3.1))))
    curve(pts, grey, 20, 255)
    circle(pts[-1][0], pts[-1][1], 12, grey_light)


def draw_steam():
    # Three soft steam wisps rising above the kitten.
    for (sx, base_y, amp, a) in ((430, 380, 26, 46), (512, 360, 30, 54),
                                 (594, 380, 26, 46)):
        for s in range(22):
            t = s / 21.0
            x = int(sx + amp * math.sin(t * 5.2))
            y = int(base_y - t * 150)
            circle(x, y, int(16 - t * 7), (255, 255, 255), int(a * (1 - t * 0.55)))


def draw_front_rim():
    # No line across the kitten: the head sits in front of the cup, so the
    # front rim is implied by the cup body below, not drawn over the chin.
    pass


def _png_chunk(ctype, data):
    chunk = struct.pack(">I", len(data)) + ctype + data
    chunk += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return chunk


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += canvas[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _png_chunk(b"IHDR", ihdr)
    png += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw_background()
    draw_table()
    draw_yarn_and_flowers()
    draw_cup()
    draw_kitten()
    draw_steam()
    draw_front_rim()
    out_dir = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = write_png(os.path.join(out_dir, "entry.png"))
    print(f"wrote {os.path.join(out_dir, 'entry.png')} ({size} bytes)")


if __name__ == "__main__":
    main()
