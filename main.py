#!/usr/bin/env python3
"""The Cat Is Innocent — one flat-bold picture, drawn with the stdlib only.

The gag: a charcoal cat sits in perfect meditation — eyes shut in two
serene arcs, chin up, one paw placed neatly, tail curled in a tidy ring,
a pale-gold halo disc behind its head — while its other front paw is
still dipped inside the goldfish bowl. The goldfish, alive and unhurt,
stares at the paw. One visual clue (the paw bridging cat and bowl)
carries the whole joke at thumbnail size; there is no text.

Rendering: shapes are scanline-filled polygons/ellipses/capsules on a
2048x2048 RGB buffer (2x supersampling), box-downsampled to 1024x1024
for clean edges, then written as a PNG with zlib+struct. No third-party
imports, so the grader sandbox needs nothing beyond Python itself.
Output: /output/entry.png (falls back to ./entry.png when /output is
not writable, e.g. a local preview run).

Revision notes (after rendering v1 and inspecting it at full size and
as a mental thumbnail):
- The core read was already right in v1: charcoal cat, gold halo, cyan
  bowl, orange fish, and the dark paw bridging cat and bowl are four
  colour blocks that cannot merge at small size, and the closed cream
  eye-arcs sell "perfectly innocent" without any caption.
- Gravel ellipses spilled below the glass outline onto the floor,
  reading as pebbles outside the bowl; they are now smaller, raised,
  and kept inside the bowl's chord at their height.
- The two straight plant fronds hung like green legs from the paw;
  they are now wavier, leafed with small ellipses, and pushed left so
  the paw owns the centre of the bowl.
- Cream toe lines on the dark paws read as white teeth/dashes at the
  base; toe separations are now stripe-grey, visible but quiet.
- The reaching leg's round cap showed as a stray bump on the cream
  belly; the leg now starts further out on the dark body so its cap
  hides against matching colour.
- The ripple rings sat half-hidden behind the leg and read as a white
  scribble at the rim; one ring now centres on the paw's entry point.
- The fish's mouth sat on its silhouette edge like a nose; it moved
  inside the head. Three small gold sparkles fill the empty upper
  right wall and extend the halo's "saintly" joke without adding a
  second prop or clue.
- Nothing else changed: one clue, no text, fish alive and unhurt.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor
SW = W * SS
SH = H * SS

# Palette: contrast first, so cat / bowl / fish never merge at thumbnail.
WALL = (247, 227, 188)      # warm cream
FLOOR = (15, 76, 92)        # deep teal
FLOOR_DARK = (10, 58, 68)
HALO = (246, 209, 134)      # pale gold
HALO_RING = (232, 184, 92)
CAT = (43, 45, 66)          # charcoal
CAT_SOFT = (74, 78, 105)    # stripe grey-violet
CREAM = (253, 243, 222)     # muzzle / belly / closed eyes
PINK = (242, 160, 181)      # nose, inner ears, toe beans
GLASS = (217, 242, 245)
WATER = (47, 168, 201)      # cyan
WATER_TOP = (110, 205, 228)
FISH = (242, 118, 46)       # orange
FISH_DARK = (214, 92, 30)
FISH_PALE = (255, 176, 102)
PLANT = (46, 158, 107)
WHITE = (255, 255, 255)
INK = (24, 24, 38)

buf = bytearray(SW * SH * 3)
_clip = None                # (x0, y0, x1, y1) in design coords, or None


def set_clip(x0, y0, x1, y1):
    global _clip
    _clip = (x0, y0, x1, y1)


def clear_clip():
    global _clip
    _clip = None


def _span(row, x0, x1, rgb):
    """Fill one supersampled scanline span [x0, x1) with a solid colour."""
    if x1 <= x0:
        return
    base = (row * SW + x0) * 3
    buf[base:base + (x1 - x0) * 3] = bytes(rgb) * (x1 - x0)


def polygon(points, rgb):
    """Scanline even-odd fill of a polygon given in design coordinates."""
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y_lo, y_hi = int(math.floor(min(ys))), int(math.ceil(max(ys)))
    if _clip is not None:
        y_lo = max(y_lo, int(_clip[1] * SS))
        y_hi = min(y_hi, int(_clip[3] * SS))
    n = len(pts)
    for row in range(max(0, y_lo), min(SH, y_hi)):
        yc = row + 0.5
        hits = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yc < y2) or (y2 <= yc < y1):
                hits.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            x0 = int(math.ceil(hits[i]))
            x1 = int(math.ceil(hits[i + 1]))
            if _clip is not None:
                x0 = max(x0, int(_clip[0] * SS))
                x1 = min(x1, int(_clip[2] * SS))
            _span(row, max(0, x0), min(SW, x1), rgb)


def ellipse(cx, cy, rx, ry, rgb, seg=72):
    polygon([(cx + rx * math.cos(2 * math.pi * i / seg),
              cy + ry * math.sin(2 * math.pi * i / seg))
             for i in range(seg)], rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def rect(x0, y0, x1, y1, rgb):
    polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb)


def capsule(p1, p2, width, rgb):
    """Thick line segment with round caps."""
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    polygon([(p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny),
             (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)], rgb)
    circle(p1[0], p1[1], width / 2, rgb)
    circle(p2[0], p2[1], width / 2, rgb)


def polyline(points, width, rgb):
    for a, b in zip(points, points[1:]):
        capsule(a, b, width, rgb)


def arc(cx, cy, rx, ry, start_deg, end_deg, width, rgb):
    """Elliptical arc as a thick polyline (angles: 0=east, 90=south)."""
    steps = max(8, int(abs(end_deg - start_deg) / 4))
    pts = []
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, width, rgb)


def ring(cx, cy, rx, ry, width, rgb):
    arc(cx, cy, rx, ry, 0, 360, width, rgb)


# ---------------------------------------------------------------- scene

def draw_room():
    rect(0, 0, W, 770, WALL)
    rect(0, 770, W, H, FLOOR)
    rect(0, 754, W, 770, (232, 205, 160))          # skirting board
    circle(352, 352, 242, HALO)                    # halo disc behind head
    ring(352, 352, 242, 242, 10, HALO_RING)
    # saintly sparkles on the empty wall — aura, not a second clue
    for sx, sy, sr in [(712, 176, 26), (866, 112, 19), (928, 262, 15)]:
        polygon([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28),
                 (sx + sr, sy), (sx + sr * 0.28, sy + sr * 0.28),
                 (sx, sy + sr), (sx - sr * 0.28, sy + sr * 0.28),
                 (sx - sr, sy), (sx - sr * 0.28, sy - sr * 0.28)],
                HALO_RING)
    ellipse(512, 898, 438, 56, FLOOR_DARK)         # floor shadow


def draw_bowl():
    ellipse(765, 848, 112, 20, (10, 58, 68))       # bowl foot shadow/base
    polygon([(700, 818), (830, 818), (806, 852), (724, 852)], (23, 96, 112))
    set_clip(0, 512, W, H)                         # flat opening at y=512
    circle(765, 655, 185, GLASS)
    clear_clip()
    set_clip(0, 548, W, H)                         # water below y=548
    circle(765, 655, 168, WATER)
    clear_clip()
    ellipse(765, 548, 128, 25, WATER_TOP)          # water surface
    # plant fronds, wavy and leafed, kept left so the paw owns centre
    polyline([(638, 792), (622, 726), (642, 664), (628, 612)], 15, PLANT)
    polyline([(668, 796), (682, 734), (666, 680)], 12, (35, 128, 86))
    for lx, ly in [(624, 700), (646, 640), (630, 614), (684, 706)]:
        ellipse(lx, ly, 17, 9, PLANT)
    # gravel along the bottom, inside the glass chord at that height
    for gx, gy, grx, col in [
            (676, 788, 24, (238, 205, 160)), (724, 802, 27, (244, 183, 166)),
            (780, 806, 29, (238, 205, 160)), (834, 800, 25, (244, 183, 166)),
            (872, 780, 21, (238, 205, 160)), (752, 786, 20, (253, 243, 222)),
            (810, 784, 20, (253, 243, 222))]:
        ellipse(gx, gy, grx, grx * 0.5, col)
    draw_fish()
    # bubbles rising from the fish toward the paw
    ring(730, 612, 11, 11, 5, WHITE)
    ring(752, 578, 8, 8, 5, WHITE)
    # glass highlight, upper left
    arc(765, 655, 152, 152, 195, 248, 13, (234, 251, 255))
    # opening interior + rim (front arc redrawn after the cat's paw)
    ellipse(765, 512, 128, 30, (142, 214, 232))
    ring(765, 512, 128, 30, 11, GLASS)
    # one ripple ring centred where the paw breaks the surface
    ring(658, 568, 62, 15, 7, WHITE)


def draw_fish():
    # tail fan (right), body, belly, fin, gill, eye, surprised mouth
    polygon([(848, 692), (928, 618), (916, 692), (928, 766)], FISH_DARK)
    ellipse(795, 692, 84, 49, FISH)
    ellipse(788, 714, 54, 25, FISH_PALE)
    ellipse(808, 716, 29, 16, FISH_DARK)
    arc(772, 692, 36, 41, -68, 68, 7, FISH_DARK)
    arc(822, 692, 30, 44, -60, 60, 7, FISH_DARK)
    circle(748, 674, 18, WHITE)
    circle(742, 676, 9, INK)
    circle(739, 672, 3, WHITE)
    ellipse(728, 704, 7, 10, (146, 58, 20))


def draw_cat():
    # haunches + body + cream belly
    ellipse(208, 788, 96, 122, CAT)
    ellipse(488, 788, 96, 122, CAT)
    ellipse(348, 688, 190, 228, CAT)
    ellipse(348, 708, 99, 152, CREAM)
    # body side stripes
    for sx, sy in [(188, 640), (182, 706), (508, 640), (514, 706)]:
        capsule((sx, sy), (sx + (26 if sx < 348 else -26), sy + 12),
                13, CAT_SOFT)
    # ears (behind head) with pink inners
    polygon([(232, 292), (252, 138), (358, 224)], CAT)
    polygon([(464, 292), (444, 138), (338, 224)], CAT)
    polygon([(258, 262), (270, 182), (326, 228)], PINK)
    polygon([(438, 262), (426, 182), (370, 228)], PINK)
    # head
    circle(348, 365, 158, CAT)
    for fx in (296, 348, 400):                     # forehead stripes
        capsule((fx, 226), (fx, 268), 14, CAT_SOFT)
    ellipse(348, 440, 87, 58, CREAM)               # muzzle
    ellipse(230, 432, 31, 17, PINK)                # blush
    ellipse(466, 432, 31, 17, PINK)
    # serene closed eyes: two cream arcs, raised brows above
    arc(270, 372, 43, 31, 185, 355, 14, CREAM)
    arc(426, 372, 43, 31, 185, 355, 14, CREAM)
    arc(270, 322, 37, 20, 195, 345, 9, CAT_SOFT)
    arc(426, 322, 37, 20, 195, 345, 9, CAT_SOFT)
    # nose + small cat mouth
    ellipse(348, 419, 21, 14, PINK)
    arc(330, 438, 19, 15, 15, 165, 7, INK)
    arc(366, 438, 19, 15, 15, 165, 7, INK)
    # whiskers
    for a, b in [((282, 428), (158, 404)), ((282, 450), (164, 468)),
                 ((414, 428), (538, 404)), ((414, 450), (532, 468))]:
        capsule(a, b, 7, WHITE)
    # neat front leg, placed just so
    capsule((280, 648), (280, 852), 74, CAT)
    ellipse(280, 868, 54, 35, CAT)
    for tx in (258, 280, 302):
        capsule((tx, 850), (tx, 878), 7, CAT_SOFT)
    # hind paws
    ellipse(202, 888, 72, 37, CAT)
    ellipse(494, 888, 72, 37, CAT)
    for tx in (176, 202, 228, 468, 494, 520):
        capsule((tx, 870), (tx, 898), 7, CAT_SOFT)
    # tail curled in a tidy ring around the base, striped
    pts = []
    for i in range(25):
        a = math.radians(18 + (162 - 18) * i / 24)
        pts.append((348 + 228 * math.cos(a), 842 + 64 * math.sin(a)))
    polyline(pts, 47, CAT)
    for deg in (45, 75, 105, 135):
        a = math.radians(deg)
        cx, cy = 348 + 228 * math.cos(a), 842 + 64 * math.sin(a)
        capsule((cx - 6, cy - 16), (cx + 6, cy + 16), 12, CAT_SOFT)
    # THE clue: the other front paw, still dipped in the bowl
    polyline([(478, 592), (586, 538), (658, 608)], 64, CAT)
    ellipse(674, 630, 51, 41, CAT)
    ellipse(674, 648, 17, 13, PINK)                # main toe bean
    for bx, by in [(640, 624), (662, 613), (688, 613), (708, 627)]:
        circle(bx, by, 10, PINK)
    capsule((640, 596), (664, 584), 8, WATER_TOP)  # wet sheen on the paw


def draw_scene():
    draw_room()
    draw_bowl()
    draw_cat()
    # front arc of the bowl rim, over the paw, so the paw reads as inside
    arc(765, 512, 128, 30, 8, 172, 12, GLASS)


# ---------------------------------------------------------------- output

def downsample():
    """Box-average the 2x buffer down to W x H RGB rows."""
    rows = []
    for y in range(H):
        row = bytearray(W * 3)
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            o = 3 * x
            row[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            row[o + 1] = (buf[i0 + 1] + buf[i0 + 4] +
                          buf[i1 + 1] + buf[i1 + 4]) >> 2
            row[o + 2] = (buf[i0 + 2] + buf[i0 + 5] +
                          buf[i1 + 2] + buf[i1 + 5]) >> 2
        rows.append(bytes(row))
    return rows


def png_bytes(rows):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + row for row in rows)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main():
    draw_scene()
    data = png_bytes(downsample())
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        with open(out, "wb") as fh:
            fh.write(data)
    except OSError:
        out = "entry.png"
        with open(out, "wb") as fh:
            fh.write(data)
    print(f"wrote {out}: {W}x{H}, {len(data)} bytes")


if __name__ == "__main__":
    main()
