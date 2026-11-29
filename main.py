#!/usr/bin/env python3
"""news-image-20261128 — front page of world news, Saturday 28 November 2026.

Python 3, standard library only (os, struct, zlib, math). No Pillow, no system
fonts, no network, no randomness, no clock. The PNG is encoded by hand and all
text is drawn from an embedded 5x7 bitmap font. Two runs write identical bytes.

Run:  python3 main.py
Writes entry.png into $MAKEFUN_OUTPUT_DIR, or /output/entry.png if /output
exists, else output/28-nov-2026-news.png next to this file.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------------------
# 5x7 bitmap font: each glyph is 7 rows of 5 cells ('1' = ink, '0' = empty).
# ---------------------------------------------------------------------------

FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01111", "10000", "10000", "10000", "01111"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01110", "10001", "10000", "10001", "01110", "11000"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "00010", "11000"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10001", "01110"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "11011", "10001"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "10001", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '(': ("00011", "00100", "01000", "01000", "01000", "00100", "00011"),
    ')': ("11000", "00100", "00010", "00010", "00010", "00100", "11000"),
    '/': ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '&': ("01110", "10001", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10111", "10000", "01110"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "01010", "00100", "11111", "00100", "01010", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '~': ("00000", "00000", "00111", "01010", "00000", "00000", "00000"),
    '^': ("00100", "01010", "00000", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '{': ("00011", "00100", "00100", "01100", "00100", "00100", "00011"),
    '}': ("11000", "00100", "00100", "00110", "00100", "00100", "11000"),
    '[': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    ']': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    '\\': ("10000", "10000", "01000", "00100", "00010", "00001", "00001"),
}

BLANK = ("00000",) * 7


def text_width(text, scale, tracking=None):
    """Pixel width of text at the given scale."""
    if tracking is None:
        tracking = scale
    adv = 5 * scale + tracking
    return len(text) * adv - tracking


def draw_text(img, x, y, text, scale, color, bold=False, tracking=None):
    """Draw text with the embedded bitmap font. Returns width drawn."""
    if tracking is None:
        tracking = scale
    adv = 5 * scale + tracking
    cx = x
    for ch in text:
        glyph = FONT.get(ch, BLANK)
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == '1':
                    px = cx + gx * scale
                    py = y + gy * scale
                    fill_rect(img, px, py, scale, scale, color)
                    if bold:
                        fill_rect(img, px + 1, py, scale, scale, color)
        cx += adv
    return cx - x - tracking


def wrap_text(text, max_width, scale, tracking=None):
    """Greedy word wrap. Returns a list of lines."""
    if tracking is None:
        tracking = scale
    words = text.split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale, tracking) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# Framebuffer and drawing primitives (RGB, 3 bytes per pixel).
# ---------------------------------------------------------------------------

def new_image():
    return bytearray(W * H * 3)


def set_pixel(img, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i] = color[0]
        img[i + 1] = color[1]
        img[i + 2] = color[2]


def fill_rect(img, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        img[i:i + len(row)] = row


def draw_line(img, x0, y0, x1, y1, color, width=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        if width == 1:
            set_pixel(img, x0, y0, color)
        else:
            r = width // 2
            fill_rect(img, x0 - r, y0 - r, width, width, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_circle(img, cx, cy, r, color, filled=False, width=1):
    if filled:
        for yy in range(cy - r, cy + r + 1):
            half = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
            fill_rect(img, cx - half, yy, half * 2 + 1, 1, color)
        return
    x = 0
    y = r
    d = 1 - r
    while x <= y:
        for px, py in ((cx + x, cy + y), (cx - x, cy + y), (cx + x, cy - y),
                       (cx - x, cy - y), (cx + y, cy + x), (cx - y, cy + x),
                       (cx + y, cy - x), (cx - y, cy - x)):
            if width == 1:
                set_pixel(img, px, py, color)
            else:
                rr = width // 2
                fill_rect(img, px - rr, py - rr, width, width, color)
        if d < 0:
            d += 2 * x + 3
        else:
            d += 2 * (x - y) + 5
            y -= 1
        x += 1


def fill_polygon(img, points, color):
    """Scanline fill of a simple polygon."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    y_min, y_max = min(ys), max(ys)
    n = len(points)
    for y in range(y_min, y_max + 1):
        xs = []
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if y0 == y1:
                continue
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            x0 = int(math.ceil(xs[i]))
            x1 = int(math.floor(xs[i + 1]))
            if x1 >= x0:
                fill_rect(img, x0, y, x1 - x0 + 1, 1, color)


# ---------------------------------------------------------------------------
# Pictograms (each drawn inside a 72x72 box at ix, iy).
# ---------------------------------------------------------------------------

def icon_drone(img, ix, iy, c):
    cx, cy = ix + 36, iy + 36
    for ex, ey in ((ix + 10, iy + 10), (ix + 62, iy + 10),
                   (ix + 10, iy + 62), (ix + 62, iy + 62)):
        draw_line(img, cx, cy, ex, ey, c, 3)
        draw_circle(img, ex, ey, 8, c, filled=False, width=2)
    fill_rect(img, cx - 12, cy - 7, 24, 14, c)
    draw_circle(img, cx, cy, 3, (255, 255, 255), filled=True)


def icon_eu(img, ix, iy, c):
    cx, cy = ix + 36, iy + 36
    for k in range(12):
        a = 2 * math.pi * k / 12 - math.pi / 2
        px = int(cx + 27 * math.cos(a))
        py = int(cy + 27 * math.sin(a))
        draw_circle(img, px, py, 3, c, filled=True)
    draw_circle(img, cx, cy, 13, c, filled=True)
    draw_circle(img, cx, cy, 8, (255, 255, 255), filled=False, width=2)


def icon_flame(img, ix, iy, c):
    pts = [(ix + 36, iy + 4), (ix + 52, iy + 24), (ix + 58, iy + 40),
           (ix + 50, iy + 58), (ix + 36, iy + 66), (ix + 22, iy + 58),
           (ix + 14, iy + 40), (ix + 20, iy + 24)]
    fill_polygon(img, pts, c)
    inner = [(ix + 36, iy + 30), (ix + 44, iy + 42), (ix + 42, iy + 54),
             (ix + 36, iy + 58), (ix + 30, iy + 54), (ix + 28, iy + 42)]
    fill_polygon(img, inner, (255, 214, 120))


def icon_shield(img, ix, iy, c):
    pts = [(ix + 16, iy + 10), (ix + 56, iy + 10), (ix + 56, iy + 36),
           (ix + 36, iy + 62), (ix + 16, iy + 36)]
    fill_polygon(img, pts, c)
    inner = [(ix + 23, iy + 17), (ix + 49, iy + 17), (ix + 49, iy + 34),
             (ix + 36, iy + 52), (ix + 23, iy + 34)]
    # white inner border: draw inner polygon outline via lines
    for i in range(len(inner)):
        x0, y0 = inner[i]
        x1, y1 = inner[(i + 1) % len(inner)]
        draw_line(img, x0, y0, x1, y1, (255, 255, 255), 2)


def icon_scales(img, ix, iy, c):
    cx = ix + 36
    draw_line(img, cx, iy + 10, cx, iy + 60, c, 3)
    draw_line(img, ix + 12, iy + 16, ix + 60, iy + 16, c, 3)
    for px in (ix + 12, ix + 60):
        draw_line(img, px, iy + 16, px - 8, iy + 36, c, 2)
        draw_line(img, px, iy + 16, px + 8, iy + 36, c, 2)
        draw_line(img, px - 9, iy + 36, px + 9, iy + 36, c, 2)
        fill_polygon(img, [(px - 9, iy + 36), (px + 9, iy + 36),
                           (px, iy + 43)], c)
    draw_line(img, cx - 9, iy + 60, cx + 9, iy + 60, c, 3)


def icon_burst(img, ix, iy, c):
    cx, cy = ix + 36, iy + 36
    for k in range(12):
        a = 2 * math.pi * k / 12
        x0 = int(cx + 10 * math.cos(a))
        y0 = int(cy + 10 * math.sin(a))
        x1 = int(cx + 30 * math.cos(a))
        y1 = int(cy + 30 * math.sin(a))
        draw_line(img, x0, y0, x1, y1, c, 3)
    draw_circle(img, cx, cy, 7, c, filled=True)
    draw_circle(img, cx, cy, 3, (255, 255, 255), filled=True)


def icon_drop(img, ix, iy, c):
    # Oil droplet: a teardrop polygon, point at the top, round at the base.
    pts = [(ix + 36, iy + 6), (ix + 52, iy + 30), (ix + 58, iy + 44),
           (ix + 52, iy + 58), (ix + 36, iy + 66), (ix + 20, iy + 58),
           (ix + 14, iy + 44), (ix + 20, iy + 30)]
    fill_polygon(img, pts, c)
    draw_circle(img, ix + 30, iy + 48, 5, (255, 255, 255), filled=True)


def icon_bolt(img, ix, iy, c):
    # Lightning bolt: a jagged polygon down the middle of the box.
    pts = [(ix + 42, iy + 4), (ix + 22, iy + 38), (ix + 34, iy + 38),
           (ix + 28, iy + 68), (ix + 50, iy + 30), (ix + 38, iy + 30)]
    fill_polygon(img, pts, c)


ICONS = {
    'drone': icon_drone,
    'eu': icon_eu,
    'flame': icon_flame,
    'shield': icon_shield,
    'scales': icon_scales,
    'burst': icon_burst,
    'drop': icon_drop,
    'bolt': icon_bolt,
}


# ---------------------------------------------------------------------------
# Content.
# ---------------------------------------------------------------------------

NAVY = (18, 32, 64)
INK = (20, 30, 50)
BODY = (70, 80, 95)
PAGE_BG = (238, 240, 243)
CARD_BG = (255, 255, 255)
CARD_BORDER = (210, 215, 220)
WHITE = (255, 255, 255)
MASTHEAD_SUB = (178, 196, 224)

CARDS = [
    dict(tag="JAZAN", accent=(178, 44, 44), icon="drop",
         headline="Houthi strike hits Saudi refinery",
         body="A projectile kills a Nepali worker and halts some operations "
              "at Aramco's Jazan plant."),
    dict(tag="UKRAINE", accent=(42, 96, 150), icon="drone",
         headline="Russia fires 155 drones overnight",
         body="Strikes hit nine regions; Estonia and Latvia scramble NATO "
              "jets over drone alerts near their borders."),
    dict(tag="NEW ZEALAND", accent=(30, 96, 60), icon="scales",
         headline="New Zealand vote ends in deadlock",
         body="Final count leaves parliament 65-65; newcomer Opportunity "
              "Party holds the balance of power."),
    dict(tag="CONGO", accent=(110, 66, 140), icon="burst",
         headline="Congo Ebola cases pass 12,000",
         body="Deaths reach 5,904 in the second-largest outbreak on record "
              "as fighting hampers the response."),
    dict(tag="USA", accent=(60, 60, 90), icon="bolt",
         headline="Hackers breach Air Force cloud",
         body="Intruders reach the Cloud One platform holding tactical, "
              "personnel and logistics data; scope unclear."),
    dict(tag="EGYPT", accent=(196, 84, 32), icon="flame",
         headline="Tanker fire kills 31 near Cairo",
         body="A fuel truck overturns on the Ring Road and bursts into "
              "flames; the driver is detained by police."),
]

FOOTER = ("Sources: CNN, Reuters, Kyiv Post, AP, WSJ, NBC"
          "  |  One day, six stories")


def draw_masthead(img):
    fill_rect(img, 0, 0, W, 150, NAVY)
    draw_text(img, 40, 38, "WORLD NEWS", 8, WHITE, bold=True)
    draw_text(img, 42, 106, "Saturday 28 November 2026", 3, MASTHEAD_SUB)
    # Globe pictogram, top right.
    gx, gy, gr = 905, 75, 46
    draw_circle(img, gx, gy, gr, WHITE, filled=False, width=3)
    # meridians: two vertical arcs approximated with short lines
    for k in range(-2, 3):
        off = k * 14
        half = int(math.sqrt(max(0, gr * gr - off * off)))
        draw_line(img, gx + off, gy - half, gx + off, gy + half, WHITE, 2)
    # latitude lines
    for dy in (-22, 0, 22):
        half = int(math.sqrt(max(0, gr * gr - dy * dy)))
        draw_line(img, gx - half, gy + dy, gx + half, gy + dy, WHITE, 2)


def draw_card(img, x, y, w, h, card):
    fill_rect(img, x, y, w, h, CARD_BG)
    # border
    fill_rect(img, x, y, w, 2, CARD_BORDER)
    fill_rect(img, x, y + h - 2, w, 2, CARD_BORDER)
    fill_rect(img, x, y, 2, h, CARD_BORDER)
    fill_rect(img, x + w - 2, y, 2, h, CARD_BORDER)
    # accent bar along the top
    fill_rect(img, x, y, w, 6, card['accent'])
    # tag
    draw_text(img, x + 20, y + 20, card['tag'], 2, card['accent'], bold=True)
    # pictogram, top right
    ICONS[card['icon']](img, x + w - 20 - 72, y + 16, card['accent'])
    # headline, up to 2 lines
    lines = wrap_text(card['headline'], w - 40, 3)
    hy = y + 100
    for ln in lines[:2]:
        draw_text(img, x + 20, hy, ln, 3, INK, bold=True)
        hy += 27
    # body, up to 3 lines
    blines = wrap_text(card['body'], w - 40, 2)
    by = y + 164
    for ln in blines[:3]:
        draw_text(img, x + 20, by, ln, 2, BODY)
        by += 19


def render():
    img = new_image()
    fill_rect(img, 0, 0, W, H, PAGE_BG)
    draw_masthead(img)
    top, left = 166, 24
    cw, chh, gap = 480, 250, 16
    for i, card in enumerate(CARDS):
        cx = left + (i % 2) * (cw + gap)
        cy = top + (i // 2) * (chh + gap)
        draw_card(img, cx, cy, cw, chh, card)
    # footer, centred, tighter tracking so it fits on one line
    fw = text_width(FOOTER, 2, tracking=1)
    draw_text(img, (W - fw) // 2, 972, FOOTER, 2, BODY, tracking=1)
    return img


# ---------------------------------------------------------------------------
# PNG encoding (hand-rolled: signature, IHDR, IDAT, IEND).
# ---------------------------------------------------------------------------

def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def encode_png(img):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += img[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def output_path():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if d:
        os.makedirs(d, exist_ok=True)
        return os.path.join(d, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "28-nov-2026-news.png")


def check_png_bytes(blob):
    """Refuse to write bytes that are not a complete 1024x1024 PNG."""
    if len(blob) < 33 or blob[:8] != b"\x89PNG\r\n\x1a\n" or blob[12:16] != b"IHDR":
        raise ValueError("encoded bytes are not a PNG image")
    w = struct.unpack(">I", blob[16:20])[0]
    h = struct.unpack(">I", blob[20:24])[0]
    if (w, h) != (W, H):
        raise ValueError("encoded PNG has the wrong size")


def main():
    png = encode_png(render())
    check_png_bytes(png)
    path = output_path()
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    print(path)


if __name__ == "__main__":
    main()
