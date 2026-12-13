import os
import struct
import zlib
import math

W = 1024
H = 1024
pix = bytearray(W * H * 3)

CREAM = (247, 232, 201)
TEAL = (23, 97, 107)
TEAL_D = (15, 70, 79)
INK = (32, 36, 43)
WHITE = (255, 252, 245)
PINK = (244, 114, 182)
PINK_L = (255, 183, 213)
PINK_D = (190, 24, 93)
YELLOW = (250, 204, 21)
SPONGE = (253, 224, 171)
RED = (220, 38, 38)
BLUE = (37, 99, 235)
GREEN = (22, 163, 74)
GREY = (148, 163, 184)


def span(y, x0, x1, col):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    row = y * W * 3
    chunk = bytes(col) * (x1 - x0 + 1)
    pix[row + x0 * 3: row + (x1 + 1) * 3] = chunk


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, col)


def ellipse(cx, cy, rx, ry, col):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(max(0.0, 1 - t * t))
        span(y, cx - dx, cx + dx, col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def poly(points, col):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], col)


def thick_line(x1, y1, x2, y2, width, col):
    r = width / 2
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col)


def arc(cx, cy, rx, ry, a0, a1, width, col):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], width, col)
        prev = p


def circle_bg(cx, cy, r):
    # background-coloured circle, split at the wall/floor line
    for y in range(int(cy - r), int(cy + r) + 1):
        t = (y - cy) / r
        if abs(t) > 1:
            continue
        dx = r * math.sqrt(max(0.0, 1 - t * t))
        span(y, cx - dx, cx + dx, CREAM if y < 725 else TEAL)


def pawprint(cx, cy, scale, col):
    ellipse(cx, cy, 34 * scale, 26 * scale, col)
    for dx, dy in [(-38, -28), (-13, -40), (13, -40), (38, -28)]:
        ellipse(cx + dx * scale, cy + dy * scale, 13 * scale, 17 * scale, col)


def draw():
    rect(0, 0, W - 1, 724, CREAM)
    rect(0, 725, W - 1, H - 1, TEAL)
    rect(0, 718, W - 1, 732, TEAL_D)
    # sparse wall confetti, kept away from the two heroes
    for x, y, c in [(70, 90, PINK), (940, 90, BLUE), (880, 180, YELLOW),
                    (90, 610, BLUE), (960, 620, PINK)]:
        circle(x, y, 14, c)

    # ---- cake (right hero), drawn first so cat paw can overlap it ----
    ellipse(742, 852, 282, 58, TEAL_D)
    ellipse(742, 840, 282, 58, GREY)
    ellipse(742, 832, 248, 46, WHITE)
    # cake body with dark rim
    rect(528, 512, 956, 828, INK)
    ellipse(742, 828, 214, 42, INK)
    rect(540, 512, 944, 820, PINK)
    ellipse(742, 820, 202, 38, PINK)
    # frosting drips down the front
    for x, ln in [(575, 90), (640, 55), (710, 105), (785, 60), (855, 95), (920, 55)]:
        ellipse(x, 545 + ln // 2, 30, ln // 2 + 22, PINK_L)
    # top
    ellipse(742, 512, 214, 72, INK)
    ellipse(742, 505, 202, 64, PINK_L)
    # huge bite out of the cake's right silhouette, where the notch carves
    # visibly against the wall: sponge scallops inside the cake, background
    # scallops bite into them, leaving a pale sponge crescent per tooth-mark
    for cx, cy, r in [(928, 572, 58), (920, 650, 66), (932, 718, 52)]:
        circle(cx, cy, r, SPONGE)
    for cx, cy, r in [(947, 572, 56), (939, 650, 64), (949, 718, 50)]:
        circle_bg(cx, cy, r)
    # crumbs under the bite
    for cx, cy, r in [(918, 862, 12), (955, 838, 10)]:
        circle(cx, cy, r, SPONGE)
    # sprinkles on the top
    for x, y, c, a in [(640, 485, RED, 20), (710, 465, BLUE, -25), (790, 490, GREEN, 35),
                       (855, 470, RED, -15), (680, 525, GREEN, 10), (820, 525, BLUE, 25),
                       (750, 520, YELLOW, -30)]:
        thick_line(x - 16, y, x + 16, y + a // 2, 11, c)
    # candles, still lit, one missing its neighbour
    for x, c in [(655, BLUE), (745, RED), (835, GREEN)]:
        rect(x - 17, 368, x + 17, 478, INK)
        rect(x - 12, 368, x + 12, 478, WHITE)
        for yy in range(382, 470, 26):
            thick_line(x - 12, yy + 10, x + 12, yy - 6, 9, c)
        ellipse(x, 332, 20, 34, YELLOW)
        ellipse(x, 342, 9, 18, RED)
    # the fourth candle, toppled on the floor by the plate
    thick_line(760, 935, 885, 968, 34, INK)
    thick_line(760, 935, 885, 968, 24, WHITE)
    for t in (0.25, 0.5, 0.75):
        x = 760 + 125 * t
        y = 935 + 33 * t
        thick_line(x - 8, y - 12, x + 8, y + 12, 9, BLUE)
    ellipse(736, 930, 22, 13, YELLOW)

    # frosting pawprint trail across the open floor: cake -> cat
    pawprint(682, 962, 0.9, PINK_L)
    pawprint(566, 936, 0.95, PINK_L)
    pawprint(452, 964, 0.9, PINK_L)

    # ---- cat (left hero): prim, upright, far too calm ----
    # tail curled neatly in front
    arc(285, 845, 215, 78, 15, 165, 52, INK)
    arc(285, 845, 215, 78, 15, 165, 34, (52, 58, 68))
    ellipse(492, 878, 46, 30, INK)
    # body
    ellipse(282, 650, 198, 262, INK)
    ellipse(282, 685, 108, 178, WHITE)          # tuxedo chest
    # haunches
    ellipse(128, 820, 88, 105, INK)
    ellipse(436, 820, 88, 105, INK)
    # front legs, straight as table legs
    rect(205, 700, 258, 905, INK)
    rect(308, 700, 361, 905, INK)
    ellipse(231, 912, 52, 28, INK)
    ellipse(335, 912, 52, 28, INK)
    # frosting all over the right front paw, toes and all
    ellipse(335, 908, 52, 28, PINK_L)
    for dx in (-34, 0, 34):
        circle(335 + dx, 884, 17, PINK_L)
    # ears
    poly([(150, 300), (168, 118), (292, 218)], INK)
    poly([(414, 300), (396, 118), (272, 218)], INK)
    poly([(182, 272), (192, 168), (258, 224)], PINK)
    poly([(382, 272), (372, 168), (306, 224)], PINK)
    # head
    circle(282, 352, 172, INK)
    # raised paw, swearing innocence, pink frosting on the pad
    thick_line(420, 620, 505, 452, 74, INK)
    ellipse(518, 425, 58, 68, INK)
    ellipse(518, 438, 30, 36, PINK)
    for dx in (-34, 0, 34):
        circle(518 + dx, 382, 15, PINK)
    # wide innocent eyes, pupils slid up and away from the cake
    ellipse(205, 330, 42, 50, WHITE)
    ellipse(360, 330, 42, 50, WHITE)
    circle(188, 312, 19, INK)
    circle(343, 312, 19, INK)
    circle(182, 304, 6, WHITE)
    circle(337, 304, 6, WHITE)
    # raised innocent brows
    arc(205, 258, 48, 24, 205, 335, 10, WHITE)
    arc(360, 258, 48, 24, 205, 335, 10, WHITE)
    # frosting beard: the giveaway, worn like a disguise
    for cx, cy, r in [(282, 452, 74), (218, 432, 52), (346, 432, 52),
                      (240, 492, 46), (324, 492, 46), (282, 512, 44)]:
        circle(cx, cy, r, PINK_L)
    circle(282, 548, 20, PINK_L)               # one drip
    circle(205, 470, 17, PINK_L)
    circle(360, 468, 15, PINK_L)
    # nose and prim little mouth on top of the frosting
    poly([(258, 420), (306, 420), (282, 448)], PINK_D)
    arc(258, 448, 26, 20, 10, 150, 9, INK)
    arc(306, 448, 26, 20, 30, 170, 9, INK)
    # whiskers, stiff with dignity
    for x1, y1, x2, y2 in [(170, 425, 55, 400), (170, 450, 60, 465),
                           (395, 425, 510, 400), (395, 450, 505, 465)]:
        thick_line(x1, y1, x2, y2, 7, WHITE)
    # a single sprinkle stuck to the forehead
    thick_line(268, 222, 300, 238, 13, RED)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pix[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    try:
        os.makedirs("/output", exist_ok=True)
        write_png("/output/entry.png")
    except OSError:
        os.makedirs("output", exist_ok=True)
        write_png(os.path.join("output", "entry.png"))


if __name__ == "__main__":
    main()
