#!/usr/bin/env python3
"""Sofa Fluff Denial: a proud golden retriever, an exploded cushion,
and a completely believable alibi. Pure standard library PNG output."""
import os
import struct
import zlib

S = 2                      # supersampling factor
W = 1024 * S
H = 1024 * S
buf = bytearray(W * H * 3)

# palette (r, g, b)
CREAM   = (252, 238, 205)
WALL    = (250, 222, 168)
WALL_D  = (238, 199, 130)
FLOOR   = (176, 112, 62)
FLOOR_D = (143, 86, 45)
RUG     = (178, 62, 58)
RUG_D   = (146, 44, 44)
SOFA    = (38, 122, 128)
SOFA_D  = (24, 88, 96)
SOFA_L  = (64, 152, 156)
INK     = (52, 34, 22)
GOLD    = (232, 164, 66)
GOLD_D  = (196, 122, 38)
GOLD_L  = (250, 199, 110)
CHEST   = (255, 232, 180)
FLUFF   = (255, 255, 252)
FLUFF_S = (205, 214, 220)
PINK    = (240, 130, 140)
WHITE   = (255, 255, 255)
BLACK   = (28, 20, 16)


def _set(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    x0, y0 = int(x * S), int(y * S)
    x1, y1 = int((x + w) * S), int((y + h) * S)
    row = bytes(c) * max(0, x1 - x0)
    for yy in range(max(0, y0), min(H, y1)):
        i = (yy * W + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    x0, x1 = int((cx - rx) * S), int((cx + rx) * S) + 1
    y0, y1 = int((cy - ry) * S), int((cy + ry) * S) + 1
    for yy in range(max(0, y0), min(H, y1)):
        dy = (yy / S - cy) / ry
        rem = 1.0 - dy * dy
        if rem < 0:
            continue
        half = rx * rem ** 0.5
        xa, xb = int((cx - half) * S), int((cx + half) * S)
        row = bytes(c) * max(0, xb - xa)
        i = (yy * W + max(0, xa)) * 3
        buf[i:i + len(row)] = row


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys) * S), int(max(ys) * S) + 1
    n = len(pts)
    for yy in range(max(0, y0), min(H, y1)):
        y = yy / S
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa, xb = int(xs[i] * S), int(xs[i + 1] * S)
            row = bytes(c) * max(0, xb - xa)
            j = (yy * W + max(0, xa)) * 3
            buf[j:j + len(row)] = row


def line(x1, y1, x2, y2, w, c):
    r = w / 2
    xa, xb = int((min(x1, x2) - r) * S), int((max(x1, x2) + r) * S) + 1
    ya, yb = int((min(y1, y2) - r) * S), int((max(y1, y2) + r) * S) + 1
    dx, dy = x2 - x1, y2 - y1
    ll = dx * dx + dy * dy or 1.0
    for yy in range(max(0, ya), min(H, yb)):
        py = yy / S
        for xx in range(max(0, xa), min(W, xb)):
            px = xx / S
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / ll))
            ddx, ddy = px - (x1 + t * dx), py - (y1 + t * dy)
            if ddx * ddx + ddy * ddy <= r * r:
                _set(xx, yy, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    import math
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def fluff(cx, cy, r):
    """One cloud of cushion stuffing: grey shade, white puffs, ink hint."""
    for ox, oy, rr in ((0, 0, 1.0), (-0.62, 0.18, 0.62), (0.62, 0.15, 0.66),
                       (-0.3, -0.42, 0.6), (0.34, -0.4, 0.58), (0, 0.42, 0.62)):
        circle(cx + ox * r, cy + oy * r + r * 0.14, rr * r, FLUFF_S)
    for ox, oy, rr in ((0, 0, 1.0), (-0.62, 0.18, 0.62), (0.62, 0.15, 0.66),
                       (-0.3, -0.42, 0.6), (0.34, -0.4, 0.58), (0, 0.42, 0.62)):
        circle(cx + ox * r, cy + oy * r, rr * r, FLUFF)
    arc(cx - r * 0.25, cy + r * 0.1, r * 0.42, r * 0.3, 0.3, 2.4, 3, FLUFF_S)


# ---------------------------------------------------------------- text
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '.': ("00000", "00000", "00000", "00000", "00000", "00000", "01100"),
    ' ': ("00000",) * 7,
}


def text(s, cx, y, px, c):
    """Centred block text; px = size of one font pixel."""
    w = len(s) * 6 * px - px
    x = cx - w / 2
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * px, y + gy * px, px * 1.04, px * 1.04, c)
        x += 6 * px


# ---------------------------------------------------------------- scene
def draw():
    # wall + floor
    rect(0, 0, 1024, 1024, WALL)
    for x in range(0, 1024, 128):
        rect(x, 0, 5, 760, WALL_D)
    rect(0, 748, 1024, 276, FLOOR)
    for y in (800, 862, 928, 990):
        rect(0, y, 1024, 6, FLOOR_D)
    for x in (140, 430, 720, 950):
        rect(x, 748, 6, 276, FLOOR_D)
    rect(0, 736, 1024, 16, WALL_D)

    # picture frame, knocked crooked by the "mystery" event
    poly([(52, 252), (218, 228), (232, 362), (66, 386)], INK)
    poly([(66, 262), (206, 242), (218, 350), (80, 370)], CREAM)
    circle(140, 292, 20, GOLD)
    poly([(80, 366), (140, 308), (178, 366)], SOFA)
    poly([(140, 366), (188, 320), (216, 354)], SOFA_D)

    # rug
    ellipse(512, 912, 430, 104, RUG_D)
    ellipse(512, 902, 430, 104, RUG)
    ellipse(512, 902, 348, 78, RUG_D)
    ellipse(512, 902, 330, 70, RUG)

    # ---- sofa (teal, behind the dog) ----
    rrect(96, 392, 832, 330, 58, INK)
    rrect(104, 400, 816, 314, 52, SOFA_D)
    rrect(128, 420, 768, 250, 44, SOFA)
    # back cushions
    rrect(150, 436, 330, 218, 36, SOFA_L)
    rrect(544, 436, 330, 218, 36, SOFA_L)
    line(512, 440, 512, 650, 8, SOFA_D)
    # seat cushions
    rrect(140, 636, 352, 96, 30, SOFA_L)
    rrect(532, 636, 352, 96, 30, SOFA_L)
    # arms
    rrect(72, 520, 138, 252, 48, INK)
    rrect(80, 528, 122, 236, 44, SOFA)
    rrect(814, 520, 138, 252, 48, INK)
    rrect(822, 528, 122, 236, 44, SOFA)
    ellipse(141, 560, 52, 34, SOFA_L)
    ellipse(883, 560, 52, 34, SOFA_L)
    # sofa feet
    rect(150, 766, 34, 44, INK)
    rect(840, 766, 34, 44, INK)

    # torn cushion on the right: jagged dark rip, fabric flaps peeled back,
    # stuffing bursting out around (not hiding) the hole
    poly([(664, 470), (724, 512), (684, 560), (744, 556), (728, 624),
          (788, 580), (836, 626), (826, 548), (884, 520), (820, 492),
          (838, 430), (768, 464), (730, 408), (706, 474)], INK)
    poly([(676, 478), (724, 514), (696, 554), (744, 550), (734, 606),
          (784, 568), (822, 606), (814, 544), (864, 520), (812, 496),
          (824, 446), (766, 476), (732, 428), (712, 480)], (14, 46, 52))
    # peeled fabric flaps
    poly([(676, 478), (612, 438), (648, 522)], SOFA_D)
    poly([(824, 446), (884, 410), (866, 500)], SOFA_D)
    poly([(734, 606), (700, 676), (786, 640)], SOFA_D)
    fluff(700, 500, 42)
    fluff(806, 540, 46)
    fluff(748, 612, 40)
    fluff(640, 470, 34)
    fluff(856, 452, 36)
    # a second, smaller rip on the left cushion
    poly([(226, 512), (262, 536), (238, 568), (282, 562), (292, 596),
          (314, 552), (340, 528), (300, 516), (292, 484), (262, 508)], INK)
    poly([(236, 518), (262, 538), (248, 560), (280, 554), (288, 580),
          (304, 550), (326, 532), (296, 522), (288, 498), (264, 516)],
         (14, 46, 52))
    fluff(238, 520, 30)
    fluff(316, 556, 28)

    # flying fluff everywhere
    for cx, cy, r in ((150, 420, 30), (330, 372, 26), (700, 330, 34),
                      (880, 380, 30), (930, 300, 22), (96, 620, 26),
                      (920, 660, 28), (596, 262, 20), (214, 330, 20),
                      (820, 230, 24), (452, 300, 18)):
        fluff(cx, cy, r)

    # ---- the dog: sitting proudly in the middle of the crime scene ----
    # tail sweeping out to the right, tip in the fluff
    arc(660, 800, 190, 86, -0.5, 1.15, 62, INK)
    arc(660, 796, 190, 86, -0.5, 1.15, 50, GOLD_D)
    arc(660, 792, 190, 86, -0.45, 1.1, 30, GOLD)
    # hind legs splayed either side
    ellipse(330, 806, 104, 78, INK)
    ellipse(330, 800, 96, 70, GOLD_D)
    ellipse(694, 806, 104, 78, INK)
    ellipse(694, 800, 96, 70, GOLD_D)
    ellipse(300, 862, 78, 34, INK)
    ellipse(300, 856, 70, 28, GOLD)
    ellipse(724, 862, 78, 34, INK)
    ellipse(724, 856, 70, 28, GOLD)
    # body, chest out
    ellipse(512, 700, 196, 208, INK)
    ellipse(512, 694, 186, 198, GOLD)
    ellipse(512, 716, 118, 158, CHEST)
    # chest fur zigzag
    poly([(462, 640), (486, 690), (512, 646), (538, 690), (562, 640),
          (556, 730), (512, 772), (468, 730)], CHEST)
    # front legs planted straight and proud
    rrect(408, 716, 62, 168, 28, INK)
    rrect(414, 716, 50, 162, 24, GOLD)
    rrect(554, 716, 62, 168, 28, INK)
    rrect(560, 716, 50, 162, 24, GOLD)
    ellipse(439, 890, 56, 30, INK)
    ellipse(439, 884, 48, 24, GOLD_L)
    ellipse(585, 890, 56, 30, INK)
    ellipse(585, 884, 48, 24, GOLD_L)
    for px in (424, 454, 570, 600):
        line(px, 868, px, 892, 6, GOLD_D)

    # floppy ears behind the head
    ellipse(378, 428, 66, 128, INK)
    ellipse(380, 424, 56, 118, GOLD_D)
    ellipse(646, 428, 66, 128, INK)
    ellipse(644, 424, 56, 118, GOLD_D)
    # head held high
    ellipse(512, 420, 168, 152, INK)
    ellipse(512, 414, 158, 142, GOLD)
    ellipse(512, 360, 120, 84, GOLD_L)
    # snout, chin up
    ellipse(512, 486, 96, 70, INK)
    ellipse(512, 480, 88, 62, CHEST)
    ellipse(512, 452, 42, 30, BLACK)
    ellipse(496, 442, 14, 9, WHITE)
    line(512, 480, 512, 508, 7, INK)
    # smug little smile, one corner lifted
    arc(478, 496, 36, 26, 0.25, 1.85, 8, INK)
    arc(546, 496, 36, 26, 1.3, 2.9, 8, INK)
    line(578, 500, 596, 486, 8, INK)
    # tongue tip poking out, unbothered
    ellipse(556, 528, 22, 26, INK)
    ellipse(556, 526, 16, 20, PINK)
    # inner-ear shading
    ellipse(384, 440, 30, 84, GOLD)
    ellipse(640, 440, 30, 84, GOLD)
    # eyes: innocent side-eye, looking away from the cushion,
    # heavy smug lids half-lowered
    for ex in (440, 584):
        ellipse(ex, 404, 34, 38, WHITE)
        circle(ex - 15, 398, 17, BLACK)
        circle(ex - 20, 391, 6, WHITE)
        poly([(ex - 36, 372), (ex + 36, 366), (ex + 34, 390),
              (ex - 34, 394)], GOLD)
        line(ex - 34, 392, ex + 34, 388, 7, INK)
    # raised, offended eyebrows (one higher: deeply insulted)
    arc(440, 356, 44, 30, 3.5, 5.9, 11, GOLD_D)
    arc(584, 342, 44, 30, 3.5, 5.9, 11, GOLD_D)
    # blush of pure innocence
    ellipse(396, 470, 30, 17, PINK)
    ellipse(628, 470, 30, 17, PINK)

    # evidence ON the dog: fluff on head, ear, paw, chest
    fluff(512, 272, 40)
    fluff(636, 330, 28)
    fluff(452, 660, 26)
    fluff(610, 880, 30)
    fluff(300, 846, 26)

    # fluff piles on the floor
    for cx, cy, r in ((168, 884, 52), (856, 880, 58), (716, 940, 44),
                      (300, 952, 48), (512, 962, 40), (96, 806, 34),
                      (936, 792, 36)):
        fluff(cx, cy, r)
    # guilty paw prints trailing away across the rug
    for px, py in ((238, 922), (788, 922)):
        ellipse(px, py, 20, 15, FLUFF_S)
        for ox in (-22, 0, 22):
            circle(px + ox, py - 22, 8, FLUFF_S)
    # stray bits
    for cx, cy, r in ((240, 760, 14), (790, 742, 15), (620, 420, 13),
                      (388, 300, 12), (880, 560, 14), (140, 700, 13)):
        fluff(cx, cy, r)

    # a damning bit of fluff stuck to the corner of the mouth
    fluff(428, 516, 18)

    # ---- speech bubble: the official statement ----
    poly([(372, 188), (478, 188), (424, 272)], INK)
    poly([(386, 188), (462, 188), (426, 254)], WHITE)
    rrect(112, 30, 800, 176, 48, INK)
    rrect(120, 38, 784, 160, 42, WHITE)
    text("I HAVE NEVER", 512, 58, 8, INK)
    text("SEEN THIS SOFA.", 512, 128, 8, INK)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            a = r0 + 6 * x
            b = r1 + 6 * x
            out[o] = (buf[a] + buf[a + 3] + buf[b] + buf[b + 3]) >> 2
            out[o + 1] = (buf[a + 1] + buf[a + 4] + buf[b + 1] + buf[b + 4]) >> 2
            out[o + 2] = (buf[a + 2] + buf[a + 5] + buf[b + 2] + buf[b + 5]) >> 2
            o += 3
    return bytes(out)


def png_bytes(rgb):
    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes(downsample())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.png"), "wb") as f:
            f.write(data)
    except OSError:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "entry.png"), "wb") as f:
            f.write(data)


if __name__ == "__main__":
    main()
