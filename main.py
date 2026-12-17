#!/usr/bin/env python3
"""Deny Everything: a cat caught on the keyboard, blaming the mouse.

Pure-stdlib flat illustration rendered to /output/entry.png (1024x1024).
The gag: one paw is still planted on the keys under a screen full of
gibberish, the wide innocent eyes deny everything, and the other paw
points accusingly at the computer mouse -- which has ears and a tail.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def C(hexs):
    return tuple(int(hexs[i:i + 2], 16) for i in (1, 3, 5))


CREAM = C("#f6e3bd")
WALLDOT = C("#eed3a3")
DESK = C("#a96f3f")
DESK_D = C("#8f5a30")
FRAME = C("#22344a")
SCREEN = C("#14424f")
SCREEN_G = C("#1b5a68")
GIB1 = C("#ffe66d")
GIB2 = C("#7ef0d4")
GIB3 = C("#ffb3c7")
CAT = C("#f59b3c")
CAT_D = C("#d97706")
CAT_L = C("#ffd9a0")
MUZZLE = C("#fff3dd")
PINK = C("#ff8fab")
INK = C("#2b2118")
WHITE = C("#ffffff")
KB = C("#334155")
KEY = C("#e8eef7")
KEY_D = C("#c3cfdf")
MOUSE = C("#9aa7b8")
MOUSE_D = C("#74839a")
BLUE = C("#5ec8e6")
RED = C("#ef476f")


def put(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(col)


def span(y, x0, x1, col):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    row = bytes(col) * (x1 - x0 + 1)
    i = (y * W + x0) * 3
    px[i:i + len(row)] = row


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, col)


def rrect(x0, y0, x1, y1, r, col):
    for y in range(int(y0), int(y1) + 1):
        dy = min(y - y0, y1 - y)
        inset = 0 if dy >= r else r - math.sqrt(max(0, r * r - (r - dy) ** 2))
        span(y, x0 + inset, x1 - inset, col)


def ellipse(cx, cy, rx, ry, col):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, col)


def poly(points, col):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], col)


def line(x0, y0, x1, y1, width, col):
    r = width / 2
    for y in range(int(min(y0, y1) - r - 1), int(max(y0, y1) + r + 2)):
        for x in range(int(min(x0, x1) - r - 1), int(max(x0, x1) + r + 2)):
            vx, vy = x1 - x0, y1 - y0
            t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / (vx * vx + vy * vy)))
            dx, dy = x - (x0 + t * vx), y - (y0 + t * vy)
            if dx * dx + dy * dy <= r * r:
                put(x, y, col)


def arc(cx, cy, r, a0, a1, width, col):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, col)
        prev = p


# 5x7 block glyphs for the gibberish the cat typed
GLYPH = {
    "a": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "s": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "d": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "f": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "g": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "h": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "j": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "k": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "l": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "w": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "e": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "r": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "t": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    ";": ["00000", "00110", "00110", "00000", "00110", "00110", "01100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
}


def text(s, x, y, scale, col):
    cx = x
    for ch in s:
        g = GLYPH.get(ch)
        if g:
            for ry, row in enumerate(g):
                for rx, bit in enumerate(row):
                    if bit == "1":
                        rect(cx + rx * scale, y + ry * scale,
                             cx + (rx + 1) * scale - 2, y + (ry + 1) * scale - 2, col)
        cx += 6 * scale


def star(cx, cy, r, col):
    pts = []
    for i in range(16):
        a = i * math.pi / 8
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, col)


def draw():
    # wall and desk
    rect(0, 0, W - 1, H - 1, CREAM)
    for gy in range(40, 760, 92):
        for gx in range(46 + (gy // 92 % 2) * 46, W, 92):
            ellipse(gx, gy, 7, 7, WALLDOT)
    poly([(0, 800), (W, 800), (W, H), (0, H)], DESK)
    rect(0, 800, W - 1, 818, DESK_D)

    # monitor with the gibberish, top-left, glowing
    rrect(52, 58, 668, 478, 26, FRAME)
    rrect(78, 84, 642, 426, 14, SCREEN)
    poly([(78, 426), (300, 84), (470, 84), (250, 426)], SCREEN_G)
    text("asdfgh;", 100, 112, 8, GIB1)
    text("qwerty;", 100, 196, 8, GIB2)
    text(";;lkjh", 100, 280, 8, GIB3)
    rect(100, 392, 168, 412, GIB1)  # blinking cursor block
    rect(322, 478, 398, 540, FRAME)      # stand neck
    rrect(262, 532, 458, 560, 12, FRAME)

    # tail curling out on the left of the keyboard
    arc(300, 800, 150, math.pi * 0.95, math.pi * 1.75, 46, CAT)
    arc(300, 800, 150, math.pi * 1.55, math.pi * 1.75, 46, CAT_D)
    ellipse(196, 700, 34, 30, CAT_L)

    # body sitting squarely on the keyboard
    ellipse(545, 700, 215, 205, CAT)
    ellipse(545, 745, 128, 140, MUZZLE)
    for sx in (420, 465, 625, 670):
        line(sx, 560, sx - 14, 625, 17, CAT_D)

    # ears
    poly([(392, 330), (368, 150), (540, 252)], CAT)
    poly([(700, 330), (724, 150), (552, 252)], CAT)
    poly([(408, 300), (396, 196), (500, 258)], PINK)
    poly([(684, 300), (696, 196), (592, 258)], PINK)

    # huge head, innocent denying face aimed at the viewer
    ellipse(546, 405, 218, 196, CAT)
    ellipse(546, 500, 138, 92, MUZZLE)
    for sx, sy in ((470, 238), (546, 226), (622, 238)):
        line(sx, sy, sx, sy + 52, 19, CAT_D)
    # raised brows: who, me?
    arc(462, 330, 58, math.pi * 1.12, math.pi * 1.88, 15, CAT_D)
    arc(632, 330, 58, math.pi * 1.12, math.pi * 1.88, 15, CAT_D)
    # wide eyes, pupils slid sideways toward the screen
    for ex in (462, 632):
        ellipse(ex, 398, 56, 68, WHITE)
        ellipse(ex - 24, 392, 27, 38, INK)
        ellipse(ex - 34, 376, 10, 13, WHITE)
        ellipse(ex - 6, 406, 5, 7, WHITE)
    ellipse(546, 478, 24, 16, PINK)                      # nose
    arc(522, 492, 26, math.pi * 0.05, math.pi * 0.95, 9, INK)   # mouth w
    arc(570, 492, 26, math.pi * 0.05, math.pi * 0.95, 9, INK)
    ellipse(408, 478, 34, 19, PINK)                      # blush
    ellipse(684, 478, 34, 19, PINK)
    for wy, tilt in ((452, -16), (486, 0), (520, 16)):  # whiskers
        line(430, wy, 268, wy + tilt, 7, INK)
        line(662, wy, 824, wy + tilt, 7, INK)

    # guilty sweat drop
    poly([(818, 232), (782, 316), (854, 316)], BLUE)
    ellipse(818, 322, 37, 34, BLUE)
    ellipse(804, 312, 11, 15, WHITE)

    # keyboard the cat is sitting on
    poly([(120, 838), (806, 838), (862, 982), (64, 982)], KB)
    for row in range(3):
        ky = 856 + row * 42
        for col in range(11):
            kx = 108 + col * 62 + row * 14
            rrect(kx, ky, kx + 50, ky + 32, 8, KEY if (row + col) % 5 else KEY_D)
    rrect(300, 940, 640, 972, 10, KEY)                   # spacebar

    # haunches planted on the keys: the cat is sitting ON the keyboard
    ellipse(408, 892, 104, 66, CAT)
    ellipse(688, 892, 104, 66, CAT)
    for hx in (368, 408, 648, 688):
        line(hx, 862, hx, 912, 9, CAT_D)

    # left paw still planted on the keys, one key glowing under it
    star(356, 872, 58, GIB1)
    line(452, 700, 372, 842, 74, CAT)
    ellipse(356, 866, 66, 46, CAT)
    for tx in (322, 356, 390):
        line(tx, 842, tx, 880, 8, CAT_D)

    # right paw pointing accusingly at the mouse
    line(690, 690, 838, 796, 70, CAT)
    ellipse(852, 806, 52, 40, CAT)
    line(884, 812, 918, 832, 26, CAT)                    # accusing toe
    for tx in (832, 858):
        line(tx, 782, tx, 814, 8, CAT_D)

    # the blamed mouse: a computer mouse with ears and a tail
    arc(958, 930, 62, math.pi * 1.15, math.pi * 2.05, 11, MOUSE_D)  # tail
    ellipse(884, 918, 76, 56, MOUSE)
    ellipse(838, 866, 26, 26, MOUSE)                     # ears
    ellipse(922, 862, 26, 26, MOUSE)
    ellipse(838, 866, 13, 13, PINK)
    ellipse(922, 862, 13, 13, PINK)
    ellipse(884, 900, 40, 34, MOUSE_D)                   # scroll dome
    ellipse(884, 888, 9, 16, RED)                        # wheel
    ellipse(846, 928, 9, 11, INK)                        # worried eye
    ellipse(922, 928, 9, 11, INK)
    line(884, 862, 884, 806, 8, MOUSE_D)                 # cord


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    draw()
    write_png("/output/entry.png")
    print("wrote /output/entry.png")
