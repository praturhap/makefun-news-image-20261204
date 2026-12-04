#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - front page for Friday 4 December 2026.

Pure standard library: a tiny software rasteriser, a hand-made 5x7 bitmap
font and a PNG encoder built on zlib/struct. No randomness, no clock.
"""
import os
import struct
import zlib

W = H = 1024
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (184, 31, 64)
GREY = (120, 114, 100)
TINT = (231, 224, 205)

buf = bytearray(PAPER * (W * H))


# ---------------------------------------------------------------- raster
def rect(x, y, w, h, c):
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(W, int(x + w)), min(H, int(y + h))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        buf[o:o + len(row)] = row


def poly(pts, c):
    ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
            if (ya <= yc < yb) or (yb <= yc < ya):
                xs.append(xa + (yc - ya) * (xb - xa) / (yb - ya))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            a, b = round(xs[i]), round(xs[i + 1])
            rect(a, y, b - a, 1, c)


def circle(cx, cy, r, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        d = r * r - (y + 0.5 - cy) ** 2
        if d >= 0:
            s = d ** 0.5
            rect(round(cx - s), y, round(cx + s) - round(cx - s), 1, c)


def line(x0, y0, x1, y1, t, c):
    dx, dy = x1 - x0, y1 - y0
    L = (dx * dx + dy * dy) ** 0.5 or 1
    nx, ny = -dy / L * t / 2, dx / L * t / 2
    poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
          (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], c)


def frame(x, y, w, h, t, c):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


# ------------------------------------------------------------------ font
G = {}


def g(ch, *rows):
    G[ch] = rows


g('A', ".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#")
g('B', "####.", "#...#", "#...#", "####.", "#...#", "#...#", "####.")
g('C', ".###.", "#...#", "#....", "#....", "#....", "#...#", ".###.")
g('D', "####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####.")
g('E', "#####", "#....", "#....", "####.", "#....", "#....", "#####")
g('F', "#####", "#....", "#....", "####.", "#....", "#....", "#....")
g('G', ".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###.")
g('H', "#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#")
g('I', ".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###.")
g('J', "..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##..")
g('K', "#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#")
g('L', "#....", "#....", "#....", "#....", "#....", "#....", "#####")
g('M', "#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#")
g('N', "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#")
g('O', ".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.")
g('P', "####.", "#...#", "#...#", "####.", "#....", "#....", "#....")
g('Q', ".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#")
g('R', "####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#")
g('S', ".####", "#....", "#....", ".###.", "....#", "....#", "####.")
g('T', "#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..")
g('U', "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.")
g('V', "#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#..")
g('W', "#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#")
g('X', "#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#")
g('Y', "#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..")
g('Z', "#####", "....#", "...#.", "..#..", ".#...", "#....", "#####")
g('0', ".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###.")
g('1', "..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###.")
g('2', ".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####")
g('3', "####.", "....#", "....#", ".###.", "....#", "....#", "####.")
g('4', "...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#.")
g('5', "#####", "#....", "####.", "....#", "....#", "#...#", ".###.")
g('6', ".###.", "#....", "#....", "####.", "#...#", "#...#", ".###.")
g('7', "#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#...")
g('8', ".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###.")
g('9', ".###.", "#...#", "#...#", ".####", "....#", "....#", ".###.")
g(' ', *["....."] * 7)
g('.', ".....", ".....", ".....", ".....", ".....", ".##..", ".##..")
g(',', ".....", ".....", ".....", ".....", ".##..", ".##..", ".#...")
g(':', ".....", ".##..", ".##..", ".....", ".##..", ".##..", ".....")
g(';', ".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#...")
g("'", ".##..", ".##..", ".#...", ".....", ".....", ".....", ".....")
g('"', ".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", ".....")
g('-', ".....", ".....", ".....", ".###.", ".....", ".....", ".....")
g('/', "....#", "....#", "...#.", "..#..", ".#...", "#....", "#....")
g('%', "##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##")
g('$', "..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#..")
g('(', "...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#.")
g(')', ".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#...")
g('°', ".##..", ".##..", ".....", ".....", ".....", ".....", ".....")
g('·', ".....", ".....", ".....", "..#..", ".....", ".....", ".....")
g('!', "..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#..")
g('?', ".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#..")
g('&', ".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#")
g('+', ".....", "..#..", "..#..", "#####", "..#..", "..#..", ".....")
g('Ç', ".###.", "#...#", "#....", "#....", "#....", "#...#", ".###.")
g('Ñ', "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#")


def glyph_blocks(ch):
    rows = G[ch]
    for ry, row in enumerate(rows):
        for rx, v in enumerate(row):
            if v == '#':
                yield rx, ry
    if ch == 'Ñ':          # tilde above the N
        for p in ((0, -1), (1, -2), (3, -2), (4, -1)):
            yield p
    if ch == 'Ç':          # cedilla
        yield (2, 7)
        yield (1, 8)


def text_w(t, s):
    return len(t) * 6 * s - s


def draw(x, y, s, t, c, bold=False):
    for i, ch in enumerate(t.upper()):
        if ch not in G:
            raise ValueError("no glyph for %r" % ch)
        ox = x + i * 6 * s
        for rx, ry in glyph_blocks(ch):
            rect(ox + rx * s, y + ry * s, s + (1 if bold else 0), s, c)


def wrap(t, maxw, s):
    lines, cur = [], ""
    for wd in t.split():
        trial = (cur + " " + wd) if cur else wd
        if text_w(trial, s) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


def para(x, y, maxw, s, t, c, lh=None, bold=False):
    lh = lh or 8 * s + 2
    for ln in wrap(t, maxw, s):
        draw(x, y, s, ln, c, bold)
        y += lh
    return y


# ------------------------------------------------------------------ icons
def flag(x, y, w, h, kind):
    rect(x - 2, y - 2, 3, h + 24, INK)  # pole
    if kind == "ua":
        rect(x, y, w, h // 2, (0, 87, 183))
        rect(x, y + h // 2, w, h - h // 2, (255, 213, 0))
    elif kind == "us":
        for i in range(7):
            rect(x, y + i * h // 7, w, max(1, h // 7), RED if i % 2 == 0 else (255, 255, 255))
        rect(x, y, w * 2 // 5, h * 4 // 7, (40, 60, 120))
    elif kind == "cn":
        rect(x, y, w, h, (222, 41, 16))
        circle(x + w * 0.22, y + h * 0.3, h * 0.17, (255, 222, 0))
    elif kind == "kp":
        rect(x, y, w, h, (36, 70, 150))
        rect(x, y + h // 8, w, h * 3 // 4, (255, 255, 255))
        rect(x, y + h // 6, w, h * 2 // 3, (237, 28, 36))
        circle(x + w * 0.35, y + h / 2, h * 0.2, (255, 255, 255))
        circle(x + w * 0.35, y + h / 2, h * 0.11, (237, 28, 36))
    elif kind == "un":
        rect(x, y, w, h, (80, 160, 220))
        circle(x + w / 2, y + h / 2, h * 0.32, (255, 255, 255))
        circle(x + w / 2, y + h / 2, h * 0.2, (80, 160, 220))


def icon_bg(ox, oy, s=76, c=TINT):
    rect(ox, oy, s, s, c)


def ic_peace(ox, oy):
    icon_bg(ox, oy)
    flag(ox + 10, oy + 8, 26, 18, "ua")
    flag(ox + 44, oy + 8, 26, 18, "us")
    rect(ox + 6, oy + 52, 64, 6, (120, 80, 40))        # table
    rect(ox + 12, oy + 58, 5, 14, (120, 80, 40))
    rect(ox + 59, oy + 58, 5, 14, (120, 80, 40))
    poly([(ox + 24, oy + 46), (ox + 52, oy + 40), (ox + 52, oy + 44), (ox + 24, oy + 50)], INK)


def ic_un(ox, oy):
    icon_bg(ox, oy)
    poly([(ox + 8, oy + 28), (ox + 38, oy + 8), (ox + 68, oy + 28)], INK)
    for i in range(5):
        rect(ox + 12 + i * 12, oy + 30, 6, 30, (250, 250, 245))
        frame(ox + 12 + i * 12, oy + 30, 6, 30, 1, INK)
    rect(ox + 6, oy + 60, 64, 8, INK)
    circle(ox + 38, oy + 22, 5, (80, 160, 220))


def ic_kimxi(ox, oy):
    icon_bg(ox, oy)
    flag(ox + 8, oy + 8, 28, 20, "kp")
    flag(ox + 42, oy + 8, 28, 20, "cn")
    rect(ox + 6, oy + 56, 64, 10, (60, 70, 60))         # armoured train
    rect(ox + 6, oy + 50, 20, 6, (60, 70, 60))
    for i in range(6):
        circle(ox + 12 + i * 10, oy + 69, 3, INK)


def ic_elnino(ox, oy):
    icon_bg(ox, oy)
    circle(ox + 28, oy + 26, 13, (240, 150, 20))
    for k in range(8):
        a = k * 0.7854
        line(ox + 28 + 17 * __import__('math').cos(a), oy + 26 + 17 * __import__('math').sin(a),
             ox + 28 + 23 * __import__('math').cos(a), oy + 26 + 23 * __import__('math').sin(a), 3, (240, 150, 20))
    rect(ox + 60, oy + 8, 8, 40, INK)                   # thermometer
    circle(ox + 64, oy + 52, 8, INK)
    rect(ox + 62, oy + 14, 4, 36, RED)
    circle(ox + 64, oy + 52, 5, RED)
    for i in range(3):
        for x in range(0, 54, 2):
            yy = oy + 56 + i * 7 + round(3 * __import__('math').sin((x + i * 9) / 5.0))
            rect(ox + 6 + x, yy, 2, 3, (30, 90, 170))


def ic_capitol(ox, oy):
    icon_bg(ox, oy)
    circle(ox + 38, oy + 30, 15, (250, 250, 245))
    rect(ox + 20, oy + 30, 36, 6, (250, 250, 245))
    rect(ox + 37, oy + 6, 2, 10, INK)
    for i in range(7):
        rect(ox + 14 + i * 8, oy + 38, 4, 18, (250, 250, 245))
    rect(ox + 8, oy + 56, 60, 6, (250, 250, 245))
    frame(ox + 8, oy + 56, 60, 6, 1, INK)
    frame(ox + 20, oy + 22, 36, 14, 1, INK)
    rect(ox + 8, oy + 62, 60, 10, INK)
    rect(ox + 50, oy + 64, 8, 6, (40, 150, 90))         # chip
    rect(ox + 52, oy + 66, 4, 2, INK)


def ic_india(ox, oy):
    icon_bg(ox, oy)
    rect(ox + 6, oy + 6, 64, 8, (255, 153, 51))
    rect(ox + 6, oy + 14, 64, 8, (255, 255, 255))
    rect(ox + 6, oy + 22, 64, 8, (19, 136, 8))
    circle(ox + 38, oy + 54, 24, (230, 200, 160))
    rect(ox + 6, oy + 54, 64, 18, TINT)
    circle(ox + 38, oy + 54, 21, (200, 150, 100))
    rect(ox + 6, oy + 54, 64, 18, TINT)
    for i in range(8):
        rect(ox + 14 + i * 7, oy + 58, 3, 12, (250, 250, 245))
    rect(ox + 8, oy + 70, 60, 3, INK)
    circle(ox + 38, oy + 42, 5, (255, 255, 255))


def ic_nepal(ox, oy):
    icon_bg(ox, oy)
    poly([(ox + 2, oy + 54), (ox + 26, oy + 12), (ox + 50, oy + 54)], (90, 100, 110))
    poly([(ox + 26, oy + 12), (ox + 20, oy + 24), (ox + 26, oy + 21), (ox + 32, oy + 24)], (255, 255, 255))
    poly([(ox + 34, oy + 54), (ox + 54, oy + 22), (ox + 74, oy + 54)], (70, 80, 90))
    poly([(ox + 54, oy + 22), (ox + 49, oy + 31), (ox + 54, oy + 29), (ox + 59, oy + 31)], (255, 255, 255))
    rect(ox + 2, oy + 54, 72, 20, (40, 110, 190))
    for i in range(3):
        for x in range(0, 72, 2):
            yy = oy + 58 + i * 6 + round(2 * __import__('math').sin((x + i * 7) / 4.0))
            rect(ox + 2 + x, yy, 2, 2, (200, 225, 250))


def ic_quake(ox, oy):
    icon_bg(ox, oy)
    poly([(ox + 8, oy + 20), (ox + 30, oy + 10), (ox + 52, oy + 14), (ox + 68, oy + 24),
          (ox + 60, oy + 34), (ox + 40, oy + 36), (ox + 18, oy + 38), (ox + 6, oy + 30)], (205, 190, 150))
    circle(ox + 38, oy + 24, 4, RED)
    pts = [(6, 56), (16, 56), (20, 46), (26, 68), (32, 50), (38, 62), (44, 54), (50, 56), (70, 56)]
    for a, b in zip(pts, pts[1:]):
        line(ox + a[0], oy + a[1], ox + b[0], oy + b[1], 3, INK)


def ic_bus(ox, oy):
    icon_bg(ox, oy)
    poly([(ox + 0, oy + 40), (ox + 40, oy + 6), (ox + 76, oy + 6), (ox + 76, oy + 76), (ox + 0, oy + 76)], (110, 125, 105))
    poly([(ox + 0, oy + 52), (ox + 40, oy + 22), (ox + 76, oy + 22), (ox + 76, oy + 30), (ox + 44, oy + 34), (ox + 0, oy + 62)], (70, 70, 70))
    rect(ox + 10, oy + 46, 22, 10, (240, 190, 40))
    rect(ox + 12, oy + 48, 5, 4, TINT)
    rect(ox + 20, oy + 48, 5, 4, TINT)
    circle(ox + 14, oy + 58, 3, INK)
    circle(ox + 28, oy + 58, 3, INK)


def ic_chess(ox, oy):
    icon_bg(ox, oy)
    for r in range(8):
        for c in range(8):
            rect(ox + 6 + c * 8, oy + 6 + r * 8, 8, 8, INK if (r + c) % 2 else (250, 250, 245))
    poly([(ox + 28, oy + 62), (ox + 28, oy + 30), (ox + 40, oy + 18), (ox + 52, oy + 26),
          (ox + 44, oy + 34), (ox + 54, oy + 62)], RED)
    rect(ox + 26, oy + 60, 30, 5, RED)


# ------------------------------------------------------------------ page
def rule(y, t, c=INK):
    rect(12, y, W - 24, t, c)


# masthead
t = "THE WORLD IN ONE DAY"
draw((W - text_w(t, 8)) // 2, 14, 8, t, INK, bold=True)
rule(76, 4)
rect(12, 82, W - 24, 1, INK)
d = "FRIDAY, 4 DECEMBER 2026"
draw(14, 91, 3, d, RED, bold=True)
tag = "FRONT PAGE EDITION - 12 STORIES - 4 CONTINENTS"
draw(W - 14 - text_w(tag, 2), 94, 2, tag, GREY)
rule(116, 3)

# lead story
rect(12, 126, 8, 240, RED)
draw(30, 128, 2, "STRIKE THU 3 DEC  /  MOURNING FRI 4 DEC", RED, bold=True)
yy = para(30, 150, 600, 5, "RUSSIAN MISSILE HITS KYIV MALL", INK, lh=46, bold=True)
draw(30, yy + 2, 3, "AT LEAST 4 KILLED, 20 IN HOSPITAL", RED, bold=True)
yy = para(30, yy + 32, 600, 2,
          "Strike on Obolon, northern Kyiv, Thursday morning; city says a 5th died. "
          "Fri 4 Dec is a day of mourning: 13 dead in Kyiv in two days. Russian strikes "
          "killed 33 across Ukraine in 24 hours. National Opera suspended work.", INK, lh=16)
assert yy <= 368, yy

# lead illustration (x 640..1012, y 126..366)
LX, LY, LW, LH = 640, 126, 372, 240
rect(LX, LY, LW, LH, (38, 42, 56))
for i in range(6):
    circle(LX + 60 + i * 60, LY + 40, 2, (230, 230, 240))
circle(LX + 250, LY + 120, 90, (62, 66, 80))
for cx, cy, r in ((190, 150, 28), (205, 112, 34), (232, 78, 38), (262, 52, 32), (292, 34, 26)):
    circle(LX + cx, LY + cy, r, (90, 92, 104))
    circle(LX + cx - 6, LY + cy - 5, r * 0.6, (112, 114, 124))
sk = [(0, 40), (22, 70), (14, 56), (26, 90), (22, 50), (24, 100), (18, 64), (26, 78), (20, 52), (28, 66),
      (16, 90), (22, 44), (26, 84)]
x = 0
for wdt, hh in sk:
    rect(LX + x, LY + LH - hh - 20, wdt + 1, hh + 20, (24, 26, 36))
    x += wdt
rect(LX + 120, LY + 150, 140, 70, (120, 124, 136))   # mall
rect(LX + 112, LY + 144, 156, 8, (160, 164, 176))
for i in range(6):
    rect(LX + 128 + i * 21, LY + 170, 12, 20, (230, 190, 90))
poly([(LX + 170, LY + 148), (LX + 186, LY + 112), (LX + 198, LY + 136), (LX + 214, LY + 100),
      (LX + 226, LY + 140), (LX + 246, LY + 120), (LX + 238, LY + 150)], (229, 82, 46))
poly([(LX + 186, LY + 148), (LX + 200, LY + 128), (LX + 210, LY + 142), (LX + 222, LY + 148)], (250, 190, 50))
rect(LX, LY + LH - 20, LW, 20, (24, 26, 36))
# missile
poly([(LX + 330, LY + 40), (LX + 340, LY + 52), (LX + 262, LY + 126), (LX + 252, LY + 116)], (225, 225, 230))
poly([(LX + 252, LY + 116), (LX + 262, LY + 126), (LX + 244, LY + 134)], RED)
poly([(LX + 330, LY + 40), (LX + 352, LY + 30), (LX + 340, LY + 52)], (250, 160, 40))
poly([(LX + 318, LY + 56), (LX + 332, LY + 70), (LX + 308, LY + 72)], (200, 200, 208))
frame(LX, LY, LW, LH, 3, INK)

rule(372, 3)

# grid
STORIES = [
    ("THU 3 DEC  /  MIAMI TALKS", "PEACE: TRUMP DOUBTS",
     "Trump: path to peace \"unclear\" after 1 Dec Putin talks. Witkoff, Kushner met Ukrainians in Miami.", ic_peace),
    ("REPORTED 4 DEC  /  UN VOTE", "UN: RETURN THE KIDS",
     "91 states demand Russia return Ukrainian children. Russia +11 opposed, 57 abstained.", ic_un),
    ("STATE VISIT 2-4 DEC", "KIM MEETS XI",
     "Kim's first China state visit: he and Xi vow closer political, economic, security ties.", ic_kimxi),
    ("WMO WARNING THU 3 DEC", "RECORD EL NIÑO",
     "WMO: strongest since 1950 records; peaks Dec-Jan, Pacific 3.7°C above normal.", ic_elnino),
    ("SENATE HEARING THU 3 DEC", "NVIDIA CEO GRILLED",
     "Huang, 4 hours before Senate panel, admitted under oath chips were smuggled to China.", ic_capitol),
    ("PARLIAMENT 3-4 DEC", "INDIA: WOMEN'S QUOTA",
     "3 bills on women's reservation passed, incl. Constitution (132nd Amendment) Bill.", ic_india),
    ("REPORTED 4 DEC  /  NEPAL", "NEPAL FLOOD TOLL 5,366",
     "August flood death toll rises to 5,366; 3,915 missing people now declared dead.", ic_nepal),
    ("REPORTED 4 DEC  /  TURKEY", "QUAKE HITS TURKEY",
     "Magnitude 5.5 earthquake shakes Çorum province in central Turkey.", ic_quake),
    ("REPORTED 4 DEC  /  MYANMAR", "MYANMAR BUS: 24 DEAD",
     "Bus with students and staff of a private school fell off a mountain road; 24 dead.", ic_bus),
    ("GAME 7  /  3-4 DEC  /  GENEVA", "CHESS: GUKESH DRAWS",
     "Champion D Gukesh drew Game 7 of the World Championship vs Javokhir Sindarov.", ic_chess),
]
GY, RH = 378, 106
CW = 494
for i, (tg, hl, sm, icf) in enumerate(STORIES):
    col, row = i % 2, i // 2
    cx = 12 + col * (CW + 12)
    cy = GY + row * RH
    icf(cx + 4, cy + 6)
    tx = cx + 92
    tw = CW - 92 - 2
    draw(tx, cy + 2, 2, tg, RED, bold=True)
    draw(tx, cy + 24, 3, hl, INK, bold=True)
    end = para(tx, cy + 48, tw, 2, sm, INK, lh=16)
    assert end <= cy + RH - 2, (hl, end - cy)
    assert text_w(hl, 3) <= tw, hl
    assert max(text_w(l, 2) for l in wrap(sm, tw, 2)) <= tw
    if row < 4:
        rect(cx, cy + RH - 4, CW, 1, GREY)
rect(12 + CW + 5, GY, 1, RH * 5 - 6, GREY)
rule(GY + RH * 5 - 2, 3)

# strip
SY = GY + RH * 5 + 4
draw(14, SY, 2, "ALSO:", RED, bold=True)
ALSO = [
    "EU FORCES BOARD RUSSIAN 'SHADOW FLEET' SHIP IN INDIAN OCEAN (2-3 DEC)",
    "UAE WITHDRAWS FROM QUAD GROUP ON SUDAN (REPORTED 4 DEC)",
    "UN APPEALS FOR $2.8 BILLION AS HUNGER HITS HORN OF AFRICA (4 DEC)",
    "DEBATE: AI PROOF OF RIEMANN HYPOTHESIS (20 NOV) AND CLAY'S $1M PRIZE",
]
for k, s_ in enumerate(ALSO):
    draw(84, SY + k * 17, 2, "· " + s_, INK)
    assert text_w("· " + s_, 2) + 84 <= W - 12, s_

# footer
rect(0, 982, W, 42, INK)
f = "THE WORLD IN ONE DAY · 4 DECEMBER 2026 · 12 STORIES"
draw((W - text_w(f, 3)) // 2, 995, 3, f, PAPER, bold=True)


# ------------------------------------------------------------------- PNG
def png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)

    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    out += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(out)


outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(outdir, exist_ok=True)
png(os.path.join(outdir, "entry.png"))
