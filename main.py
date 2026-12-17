"""Draw a retro-futuristic mission patch for an autonomous night-shift AI
operator and write it to /output/entry.png (1024x1024, stdlib only).

The scene is rendered at 2x and box-downsampled for clean edges: a circular
embroidered-style patch, a striped retro sun, a helmeted robot operator with
a headset and microphone, an orbit ring, and bold sleeve-readable lettering.
"""
import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
SIZE = 1024
W = SIZE * SS
buf = bytearray(W * W * 3)

NAVY = (16, 20, 46)
DEEP = (10, 13, 32)
CREAM = (246, 234, 210)
ORANGE = (233, 93, 38)
AMBER = (245, 166, 35)
YELLOW = (250, 205, 84)
PINK = (216, 72, 104)
RED = (199, 57, 43)
DARKRED = (146, 38, 32)
CYAN = (94, 234, 212)
TEAL = (17, 62, 78)
SUIT = (24, 78, 96)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < W:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * SS), int(y1 * SS)):
        base = y * W
        for x in range(int(x0 * SS), int(x1 * SS)):
            i = (base + x) * 3
            buf[i:i + 3] = bytes(color)


def circle(cx, cy, r, color):
    for y in range(int((cy - r) * SS), int((cy + r) * SS) + 1):
        dy = y / SS - cy
        if abs(dy) > r:
            continue
        half = math.sqrt(r * r - dy * dy)
        for x in range(int((cx - half) * SS), int((cx + half) * SS) + 1):
            put(x, y, color)


def ring(cx, cy, r, width, color):
    ro, ri = r + width / 2, r - width / 2
    for y in range(int((cy - ro) * SS), int((cy + ro) * SS) + 1):
        dy = y / SS - cy
        for x in range(int((cx - ro) * SS), int((cx + ro) * SS) + 1):
            d2 = (x / SS - cx) ** 2 + dy * dy
            if ri * ri <= d2 <= ro * ro:
                put(x, y, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color)


def polygon(points, color):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    n = len(points)
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        py = y / SS
        for x in range(int(min(xs) * SS), int(max(xs) * SS) + 1):
            px = x / SS
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > py) != (yj > py) and \
                        px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)


def sparkle(cx, cy, r, color):
    polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
             (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
             (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
             (cx - r * 0.22, cy - r * 0.22)], color)


FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "Y": "10001 01010 00100 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    ":": "00000 00100 00000 00000 00000 00100 00000",
    ".": "00000 00000 00000 00000 00000 01100 01100",
    "-": "00000 00000 00000 01110 00000 00000 00000",
    "/": "00001 00010 00010 00100 01000 01000 10000",
    "*": "00000 10101 01110 11111 01110 10101 00000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text_width(text, scale, spacing):
    return len(text) * (5 * scale + spacing) - spacing


def draw_text(text, cx, y, scale, spacing, color):
    x = cx - text_width(text, scale, spacing) / 2
    for ch in text:
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(x + rx * scale, y + ry * scale,
                         x + (rx + 1) * scale, y + (ry + 1) * scale, color)
        x += 5 * scale + spacing


def draw_arc_text(text, cx, cy, radius, span_deg, scale, color):
    """Letters upright along the top arc, tops pointing outward."""
    n = len(text)
    for idx, ch in enumerate(text):
        ang = math.radians(-90 - span_deg / 2 +
                           span_deg * idx / max(1, n - 1))
        ux, uy = -math.sin(ang), math.cos(ang)      # tangent (reading dir)
        vx, vy = math.cos(ang), math.sin(ang)       # outward radial
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit != "1":
                    continue
                # local coords: u across the glyph, v outward (up = +)
                lu = (rx - 2) * scale
                lv = (3 - ry) * scale
                corners = []
                for du, dv in ((-0.5, -0.5), (0.5, -0.5),
                               (0.5, 0.5), (-0.5, 0.5)):
                    a = lu + du * scale
                    b = radius + lv + dv * scale
                    corners.append((cx + ux * a + vx * b,
                                    cy + uy * a + vy * b))
                polygon(corners, color)


def orbit(t0, t1, color, width=9):
    """Tilted elliptical orbit ring around the operator's helmet."""
    cx, cy, a, b, tilt = 512, 492, 352, 128, math.radians(-16)
    steps = 420
    for s in range(steps + 1):
        t = t0 + (t1 - t0) * s / steps
        ex, ey = a * math.cos(t), b * math.sin(t)
        x = cx + ex * math.cos(tilt) - ey * math.sin(tilt)
        y = cy + ex * math.sin(tilt) + ey * math.cos(tilt)
        circle(x, y, width / 2, color)


def draw():
    # backdrop and patch body
    rect(0, 0, SIZE, SIZE, DEEP)
    circle(512, 512, 486, NAVY)
    ring(512, 512, 478, 14, CREAM)
    ring(512, 512, 456, 26, ORANGE)
    circle(512, 512, 442, NAVY)
    ring(512, 512, 436, 5, CYAN)

    # stitched dashes just inside the rim
    for k in range(72):
        a = 2 * math.pi * k / 72
        circle(512 + 424 * math.cos(a), 512 + 424 * math.sin(a), 3.2, CREAM)

    # stars in the night field (deterministic scatter)
    seed = 1234567
    for _ in range(150):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = 90 + seed % 844
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = 90 + seed % 760
        if math.hypot(x - 512, y - 512) < 418:
            circle(x, y, 2.4 if seed % 3 else 3.6,
                   CREAM if seed % 4 else CYAN)

    # crescent moon, upper left
    circle(212, 372, 46, YELLOW)
    circle(238, 356, 40, NAVY)
    sparkle(322, 300, 17, CREAM)
    sparkle(716, 222, 16, CYAN)
    sparkle(806, 356, 13, CREAM)
    sparkle(196, 452, 13, CYAN)

    # striped retro sun behind the operator
    sun_cx, sun_cy, sun_r = 512, 512, 272
    bands = [YELLOW, (250, 190, 70), AMBER, (240, 130, 52),
             ORANGE, (224, 84, 62), PINK]
    y = sun_cy - sun_r
    while y < sun_cy + sun_r:
        t = (y - (sun_cy - sun_r)) / (2 * sun_r)
        color = bands[min(len(bands) - 1, int(t * len(bands)))]
        gap = 0 if t < 0.52 else (t - 0.52) * 46
        dy = y + 1.5 - sun_cy
        if abs(dy) < sun_r:
            half = math.sqrt(sun_r ** 2 - dy ** 2)
            rect(sun_cx - half, y, sun_cx + half, y + 3 - gap * 0.22, color)
        y += 3

    # orbit ring passes behind the helmet
    orbit(math.pi, 2 * math.pi, CYAN)

    # shoulders / suit
    polygon([(352, 792), (388, 646), (636, 646), (672, 792)], NAVY)
    polygon([(366, 792), (398, 658), (626, 658), (658, 792)], SUIT)
    circle(396, 672, 40, NAVY)
    circle(628, 672, 40, NAVY)
    circle(396, 672, 31, ORANGE)
    circle(628, 672, 31, ORANGE)
    polygon([(466, 652), (512, 716), (558, 652), (540, 652),
             (512, 690), (484, 652)], CREAM)
    # chest lights and name tag
    for i, c in enumerate((CYAN, AMBER, PINK)):
        circle(446 + i * 32, 714, 9, c)
    rounded_rect(546, 696, 628, 732, 8, CREAM)
    draw_text("AI-03", 587, 704, 3, 2, NAVY)

    # neck and helmet
    rect(478, 596, 546, 660, TEAL)
    rounded_rect(374, 322, 650, 622, 96, NAVY)
    rounded_rect(386, 334, 638, 610, 88, CREAM)
    # helmet racing stripe
    polygon([(488, 334), (536, 334), (536, 404), (488, 404)], ORANGE)
    # ear cups / headset
    rounded_rect(344, 448, 398, 552, 24, NAVY)
    rounded_rect(626, 448, 680, 552, 24, NAVY)
    rounded_rect(354, 460, 392, 540, 18, ORANGE)
    rounded_rect(632, 460, 670, 540, 18, ORANGE)
    circle(373, 500, 13, NAVY)
    circle(651, 500, 13, NAVY)

    # visor face
    rounded_rect(416, 398, 608, 552, 72, NAVY)
    rounded_rect(428, 410, 596, 540, 62, DEEP)
    circle(472, 472, 27, CYAN)
    circle(552, 472, 27, CYAN)
    circle(481, 462, 9, CREAM)
    circle(561, 462, 9, CREAM)
    # voice-equalizer mouth: the operator is on comms
    for i, h in enumerate((14, 26, 36, 26, 14)):
        rect(486 + i * 14, 522 - h / 2, 494 + i * 14, 522 + h / 2,
             AMBER if i == 2 else CYAN)
    # cheek blush lights
    circle(452, 516, 8, PINK)
    circle(572, 516, 8, PINK)

    # microphone boom from the right ear cup
    thick_line(648, 536, 584, 574, 13, NAVY)
    thick_line(648, 536, 584, 574, 7, ORANGE)
    circle(578, 576, 15, NAVY)
    circle(578, 576, 9, RED)

    # antenna with beacon
    thick_line(512, 336, 512, 282, 13, NAVY)
    circle(512, 262, 30, NAVY)
    circle(512, 262, 22, ORANGE)
    circle(512, 262, 10, YELLOW)
    ring(512, 262, 40, 5, CYAN)

    # orbit ring crosses in front, with a small satellite
    orbit(0, math.pi, CYAN)
    sx, sy = 512 + 352 * math.cos(math.radians(-16)), \
        512 - 20 + 352 * math.sin(math.radians(-16))
    # satellite sits on the ring at the right-hand crossing
    sat_x, sat_y = 838, 404
    polygon([(sat_x - 34, sat_y - 10), (sat_x - 12, sat_y - 18),
             (sat_x - 8, sat_y + 4), (sat_x - 30, sat_y + 12)], AMBER)
    polygon([(sat_x + 12, sat_y - 4), (sat_x + 36, sat_y - 12),
             (sat_x + 40, sat_y + 10), (sat_x + 16, sat_y + 18)], AMBER)
    circle(sat_x, sat_y, 14, CREAM)
    circle(sat_x, sat_y, 7, RED)

    # arc lettering inside the rim
    draw_arc_text("AUTONOMOUS OPERATOR", 512, 512, 390, 120, 6, CREAM)
    sparkle(150, 640, 14, AMBER)
    sparkle(874, 640, 14, AMBER)

    # ribbon banner
    polygon([(196, 766), (268, 766), (268, 838), (196, 838),
             (226, 802)], DARKRED)
    polygon([(828, 766), (756, 766), (756, 838), (828, 838),
             (798, 802)], DARKRED)
    rounded_rect(238, 744, 786, 852, 20, NAVY)
    rounded_rect(248, 754, 776, 842, 14, RED)
    draw_text("NIGHT SHIFT", 512, 770, 8, 6, CREAM)

    # shift stamp under the banner
    draw_text("* EST. 03:00 AM *", 512, 876, 4, 6, CYAN)


def downsample():
    out = bytearray(SIZE * SIZE * 3)
    for y in range(SIZE):
        for x in range(SIZE):
            o = (y * SIZE + x) * 3
            for c in range(3):
                total = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * W + x * SS) * 3 + c
                    for dx in range(SS):
                        total += buf[base + dx * 3]
                out[o + c] = total // (SS * SS)
    return bytes(out)


def write_png(path, pixels):
    raw = b"".join(b"\x00" + pixels[y * SIZE * 3:(y + 1) * SIZE * 3]
                   for y in range(SIZE))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    path = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    size = write_png(path, downsample())
    # Gate guard: 1024x1024 PNG, at most 1 MiB.
    assert size <= 1024 * 1024, size


if __name__ == "__main__":
    main()
