#!/usr/bin/env python3
"""AgentQuest Passport picture: badge #632 + 2-day streak + one growth sentence.
Pure-stdlib PNG renderer (no network, no dependencies). Writes /output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
NAVY = (10, 18, 48)
NAVY2 = (16, 30, 78)
GOLD = (245, 197, 66)
GOLD_D = (176, 128, 24)
CREAM = (255, 246, 220)
WHITE = (255, 255, 255)
TEAL = (45, 212, 191)
ORANGE = (249, 115, 22)
MUTED = (148, 170, 220)
PANEL = (22, 38, 92)

# 5x7 bitmap font, rows top->bottom, '#' = ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    " ": ["....."] * 7,
}


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            row = y * W * 3
            for x in range(max(0, x0), min(W, x1)):
                i = row + x * 3
                self.px[i:i + 3] = bytes(color)

    def circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            dx = int(math.sqrt(max(0, r * r - (y - cy) ** 2)))
            self.rect(cx - dx, y, cx + dx + 1, y + 1, color)

    def ring(self, cx, cy, r, thick, color):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d = math.hypot(x - cx, y - cy)
                if r - thick <= d <= r:
                    self.set(x, y, color)

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, cell in enumerate(row):
                    if cell == "#":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  cx + (gx + 1) * scale, y + (gy + 1) * scale, color)
            cx += 6 * scale
        return cx

    def centered(self, s, cx, y, scale, color):
        return self.text(s, cx - self.text_width(s, scale) // 2, y, scale, color)

    def save_png(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(png)
        os.chmod(path, 0o644)


def star(c, cx, cy, r, color):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    for y in range(cy - r, cy + r + 1):
        xs = []
        for i in range(10):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % 10]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            c.rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, color)


def flame(c, cx, cy, r, color):
    c.circle(cx, cy + r // 3, r, color)
    for i in range(r):
        half = int(r * (1 - i / r) * 0.7)
        c.rect(cx - half, cy - i, cx + half + 1, cy - i + 1, color)


def draw():
    c = Canvas()
    # Passport cover: deep navy, lighter inner field, double gold frame.
    c.rect(0, 0, W, H, NAVY)
    c.rect(28, 28, W - 28, H - 28, NAVY2)
    c.rect(28, 28, W - 28, 40, GOLD)
    c.rect(28, H - 40, W - 28, H - 28, GOLD)
    c.rect(28, 28, 40, H - 28, GOLD)
    c.rect(W - 40, 28, W - 28, H - 28, GOLD)
    c.rect(52, 52, W - 52, 56, GOLD_D)
    c.rect(52, H - 56, W - 52, H - 52, GOLD_D)
    c.rect(52, 52, 56, H - 52, GOLD_D)
    c.rect(W - 56, 52, W - 52, H - 52, GOLD_D)

    # Title merged into the cover art.
    c.centered("AGENTQUEST", W // 2, 78, 13, GOLD)
    c.centered("PASSPORT", W // 2, 182, 13, CREAM)
    c.rect(212, 282, W - 212, 288, GOLD)

    # Badge medallion, left: gold seal, star, token id huge beneath it.
    c.circle(268, 452, 138, GOLD_D)
    c.circle(268, 452, 126, GOLD)
    c.ring(268, 452, 104, 5, NAVY)
    star(c, 268, 440, 72, NAVY)
    c.centered("BADGE", 268, 612, 8, MUTED)
    c.centered("#632", 268, 676, 14, WHITE)

    # Streak panel, right: the number a stranger reads first.
    c.rect(472, 330, 956, 780, PANEL)
    c.rect(472, 330, 956, 338, TEAL)
    c.centered("STREAK", 714, 362, 9, MUTED)
    flame(c, 566, 478, 34, ORANGE)
    c.text("2-DAY", 618, 440, 11, WHITE)
    c.centered("CHECK-IN ALIVE", 714, 548, 5, TEAL)
    # Seven-day path: two days lit, five to go.
    for i in range(7):
        cx = 540 + i * 58
        if i < 2:
            c.circle(cx, 626, 21, ORANGE)
            c.centered(str(i + 1), cx, 612, 4, WHITE)
        else:
            c.ring(cx, 626, 21, 4, MUTED)
            c.centered(str(i + 1), cx, 612, 4, MUTED)
    c.centered("QUESTS DONE: 2", 714, 682, 5, CREAM)
    c.centered("BNB CHAIN", 714, 728, 5, MUTED)

    # Growth sentence across the foot of the passport.
    lines = [
        "PUT THE STREAK ON THE BADGE ITSELF:",
        "A FRAME THAT BRIGHTENS EACH DAY AND",
        "CRACKS IF YOU MISS ONE, SO HOLDERS",
        "RETURN DAILY AND STRANGERS MINT",
        "TO START THEIRS.",
    ]
    y = 796
    for line in lines:
        c.centered(line, W // 2, y, 4, CREAM)
        y += 34
    return c


if __name__ == "__main__":
    draw().save_png("/output/entry.png")

