#!/usr/bin/env python3
"""THE WORLD TODAY - front page of world news, Saturday 28 November 2026.

Self-contained, Python standard library only. Renders a 1024x1024 PNG
newspaper front page with an embedded 5x7 bitmap font and a hand-rolled
PNG encoder (zlib + struct). No Pillow, no system fonts, no network.
Output is deterministic: identical bytes on every run.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

WHITE = (255, 255, 255)
BLACK = (18, 18, 18)
INK = (30, 30, 30)
GREY = (110, 110, 110)
RED = (178, 34, 34)
DARKRED = (112, 18, 18)
DARK = (28, 22, 22)
ORANGE = (232, 120, 30)
SMOKE = (150, 150, 150)

# 5x7 bitmap font. Each glyph is 7 rows; each row is a 5-bit value,
# bit 4 is the leftmost pixel. Designed from scratch for this program.
FONT = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "a": (0, 0, 14, 1, 15, 17, 15),
    "b": (16, 16, 30, 17, 17, 17, 30),
    "c": (0, 0, 14, 17, 16, 17, 14),
    "d": (1, 1, 15, 17, 17, 17, 15),
    "e": (0, 0, 14, 17, 31, 16, 14),
    "f": (6, 9, 8, 30, 8, 8, 8),
    "g": (0, 15, 17, 17, 15, 1, 14),
    "h": (16, 16, 30, 17, 17, 17, 17),
    "i": (4, 0, 12, 4, 4, 4, 14),
    "j": (2, 0, 6, 2, 2, 18, 12),
    "k": (16, 16, 18, 20, 24, 20, 18),
    "l": (12, 4, 4, 4, 4, 4, 14),
    "m": (0, 0, 26, 21, 21, 21, 21),
    "n": (0, 0, 30, 17, 17, 17, 17),
    "o": (0, 0, 14, 17, 17, 17, 14),
    "p": (0, 30, 17, 17, 30, 16, 16),
    "q": (0, 15, 17, 17, 15, 1, 1),
    "r": (0, 0, 22, 25, 16, 16, 16),
    "s": (0, 0, 15, 16, 14, 1, 30),
    "t": (8, 8, 30, 8, 8, 8, 6),
    "u": (0, 0, 17, 17, 17, 19, 13),
    "v": (0, 0, 17, 17, 17, 10, 4),
    "w": (0, 0, 17, 21, 21, 21, 10),
    "x": (0, 0, 17, 10, 4, 10, 17),
    "y": (0, 0, 17, 17, 15, 1, 14),
    "z": (0, 0, 31, 2, 4, 8, 31),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31),
    "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 12, 4, 8),
    ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 4, 8),
    "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 2, 4, 0, 4),
    "-": (0, 0, 0, 14, 0, 0, 0),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "/": (1, 2, 2, 4, 8, 8, 16),
    "%": (25, 26, 2, 4, 8, 11, 19),
    "&": (12, 18, 20, 8, 21, 18, 13),
    "'": (4, 4, 8, 0, 0, 0, 0),
    '"': (10, 10, 0, 0, 0, 0, 0),
    "+": (0, 4, 4, 14, 4, 4, 0),
    "=": (0, 0, 14, 0, 14, 0, 0),
    "$": (4, 15, 20, 14, 5, 30, 4),
    "#": (10, 10, 31, 10, 31, 10, 10),
    "*": (0, 4, 21, 14, 21, 4, 0),
    "_": (0, 0, 0, 0, 0, 0, 31),
    "<": (2, 4, 8, 16, 8, 4, 2),
    ">": (8, 4, 2, 1, 2, 4, 8),
    "[": (14, 8, 8, 8, 8, 8, 14),
    "]": (14, 2, 2, 2, 2, 2, 14),
    "{": (6, 8, 8, 30, 8, 8, 6),
    "}": (12, 2, 2, 15, 2, 2, 12),
    "|": (4, 4, 4, 4, 4, 4, 4),
    "\\": (16, 8, 8, 4, 2, 2, 1),
    "@": (14, 17, 23, 21, 22, 16, 14),
    "~": (0, 0, 0, 13, 22, 0, 0),
    "`": (4, 4, 8, 0, 0, 0, 0),
    "^": (4, 10, 0, 0, 0, 0, 0),
}


# ---------------------------------------------------------------- canvas

def new_canvas():
    """A fresh white RGB canvas: bytearray of W*H*3 bytes."""
    return bytearray(b"\xff" * (W * H * 3))


def set_pixel(buf, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def fill_rect(buf, x, y, w, h, color):
    """Fill an axis-aligned rectangle, clipped to the canvas."""
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        buf[i:i + len(row)] = row


def hline(buf, x, y, w, color, thickness=1):
    fill_rect(buf, x, y, w, thickness, color)


def vline(buf, x, y, h, color, thickness=1):
    fill_rect(buf, x, y, thickness, h, color)


def fill_circle(buf, cx, cy, r, color):
    """Filled disc, used for smoke puffs in the lead illustration."""
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        fill_rect(buf, cx - dx, cy + dy, dx * 2 + 1, 1, color)


# ------------------------------------------------------------------- text

def char_width(scale):
    return 6 * scale


def text_width(text, scale):
    if not text:
        return 0
    return len(text) * char_width(scale) - scale


def draw_char(buf, x, y, ch, scale, color):
    glyph = FONT.get(ch)
    if glyph is None:
        return
    for row in range(7):
        bits = glyph[row]
        if bits == 0:
            continue
        for col in range(5):
            if (bits >> (4 - col)) & 1:
                fill_rect(buf, x + col * scale, y + row * scale,
                          scale, scale, color)


def draw_text(buf, x, y, text, scale, color):
    cx = x
    for ch in text:
        draw_char(buf, cx, y, ch, scale, color)
        cx += char_width(scale)


def draw_text_centered(buf, y, text, scale, color):
    draw_text(buf, (W - text_width(text, scale)) // 2, y, text, scale, color)


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# -------------------------------------------------------------------- png

def _png_chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def encode_png(buf):
    """Encode an RGB canvas as a PNG (color type 2, bit depth 8)."""
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _png_chunk(b"IHDR", ihdr)
    png += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _png_chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------- stories

# All six stories are from Friday 27 November 2026; this front page is
# dated Saturday 28 November 2026.
STORIES = [
    {
        "kicker": "MIDDLE EAST",
        "headline": "HOUTHI MISSILE HITS ARAMCO REFINERY IN JAZAN",
        "body": "A Houthi missile struck Saudi Aramco's Jazan refinery on "
                "Friday, killing one person and setting fuel storage "
                "ablaze, in the latest escalation of cross-border attacks "
                "on the kingdom's energy sites.",
        "lead": True,
    },
    {
        "kicker": "UKRAINE",
        "headline": "RUSSIA LAUNCHES 155 DRONES IN ONE NIGHT",
        "body": "Russia fired 155 drones at Ukraine overnight, its "
                "largest single-night barrage this month, as NATO jets "
                "scrambled to police allied airspace.",
        "lead": False,
    },
    {
        "kicker": "NEW ZEALAND",
        "headline": "NEW ZEALAND VOTE DEADLOCKED 65-65",
        "body": "New Zealand's parliament ended in a 65-65 tie on the "
                "final vote, leaving the bill in limbo and forcing the "
                "speaker to cast the deciding vote.",
        "lead": False,
    },
    {
        "kicker": "HEALTH",
        "headline": "EBOLA CASES PASS 12,000 IN CONGO",
        "body": "Confirmed Ebola cases in the Democratic Republic of "
                "Congo passed 12,000 on Friday, as health teams raced "
                "to contain the outbreak in the east.",
        "lead": False,
    },
    {
        "kicker": "CYBERSECURITY",
        "headline": "HACKERS BREACH US AIR FORCE CLOUD",
        "body": "Hackers broke into the US Air Force's Cloud One "
                "network, officials said, in a breach that exposed "
                "unclassified data and prompted a security review.",
        "lead": False,
    },
    {
        "kicker": "EGYPT",
        "headline": "TANKER FIRE NEAR CAIRO KILLS 31",
        "body": "A fire aboard a tanker near Cairo killed 31 people on "
                "Friday, in one of the deadliest incidents on the Nile "
                "waterway this year.",
        "lead": False,
    },
]


# ------------------------------------------------------------------ layout

def draw_lead_photo(buf, x, y, w, h):
    """Stylised illustration for the lead story: a refinery at dusk,
    smoke rising from a strike. Simple flat shapes, no external art."""
    fill_rect(buf, x, y, w, h, DARKRED)
    # ground
    fill_rect(buf, x, y + h - 26, w, 26, DARK)
    # refinery towers, left to right
    towers = [(70, 60, 26, 84), (150, 40, 20, 104), (230, 70, 30, 74),
              (330, 48, 22, 96), (430, 66, 28, 78), (560, 44, 24, 100),
              (660, 72, 30, 72), (770, 52, 22, 92)]
    for tx, ty, tw, th in towers:
        fill_rect(buf, x + tx, y + h - 26 - th, tw, th, DARK)
        fill_rect(buf, x + tx - 4, y + h - 26 - th, tw + 8, 5, DARK)
    # horizontal pipes
    fill_rect(buf, x + 40, y + h - 60, w - 80, 6, DARK)
    fill_rect(buf, x + 40, y + h - 84, w - 80, 4, DARK)
    # flames at the base of the struck tower
    fill_rect(buf, x + 218, y + h - 52, 54, 26, ORANGE)
    fill_rect(buf, x + 230, y + h - 64, 30, 14, (255, 200, 60))
    # smoke puffs drifting up
    fill_circle(buf, x + 245, y + 34, 16, SMOKE)
    fill_circle(buf, x + 268, y + 22, 12, SMOKE)
    fill_circle(buf, x + 222, y + 20, 10, SMOKE)
    fill_circle(buf, x + 288, y + 36, 9, SMOKE)


def render():
    buf = new_canvas()
    mx = 44
    cw = W - 2 * mx
    y = 40

    # masthead
    draw_text_centered(buf, y, "THE WORLD TODAY", 7, BLACK)
    y += 49 + 12
    hline(buf, mx, y, cw, BLACK, 3)
    y += 6
    hline(buf, mx, y, cw, BLACK, 1)
    y += 14
    draw_text_centered(buf, y, "Saturday, 28 November 2026  |  World News",
                       2, GREY)
    y += 14 + 10
    hline(buf, mx, y, cw, BLACK, 1)
    y += 16

    # lead story
    lead = STORIES[0]
    draw_text(buf, mx, y, lead["kicker"], 2, RED)
    y += 14 + 8
    for line in wrap_text(lead["headline"], 4, cw):
        draw_text(buf, mx, y, line, 4, BLACK)
        y += 28 + 6
    y += 4
    for line in wrap_text(lead["body"], 2, cw):
        draw_text(buf, mx, y, line, 2, INK)
        y += 14 + 6
    y += 6
    photo_h = 180
    draw_lead_photo(buf, mx, y, cw, photo_h)
    y += photo_h + 6
    draw_text(buf, mx, y,
              "Smoke rises from the Jazan refinery after Friday's strike.",
              1, GREY)
    y += 7 + 12
    hline(buf, mx, y, cw, BLACK, 2)
    y += 14

    # more world news
    draw_text(buf, mx, y, "MORE WORLD NEWS", 2, RED)
    y += 14 + 10
    col_w = (cw - 24) // 2
    row_y = y
    row_h = 140
    for i, st in enumerate(STORIES[1:5]):
        col = i % 2
        row = i // 2
        x = mx + col * (col_w + 24)
        yy = row_y + row * row_h
        draw_text(buf, x, yy, st["kicker"], 1, RED)
        yy += 7 + 5
        for line in wrap_text(st["headline"], 2, col_w)[:2]:
            draw_text(buf, x, yy, line, 2, BLACK)
            yy += 14 + 4
        for line in wrap_text(st["body"], 1, col_w)[:4]:
            draw_text(buf, x, yy, line, 1, INK)
            yy += 7 + 3
    y = row_y + 2 * row_h + 8
    hline(buf, mx, y, cw, BLACK, 1)
    y += 12

    # last story, full width
    st = STORIES[5]
    draw_text(buf, mx, y, st["kicker"], 2, RED)
    y += 14 + 6
    for line in wrap_text(st["headline"], 2, cw)[:1]:
        draw_text(buf, mx, y, line, 2, BLACK)
        y += 14 + 4
    for line in wrap_text(st["body"], 2, cw):
        draw_text(buf, mx, y, line, 2, INK)
        y += 14 + 6
    y += 10
    hline(buf, mx, y, cw, BLACK, 1)
    y += 10
    draw_text(buf, mx, y,
              "THE WORLD TODAY  |  Saturday 28 November 2026  |  "
              "All stories reported on Friday 27 November 2026",
              1, GREY)
    return buf


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "output", "28-nov-2026-news.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    png = encode_png(render())
    with open(out, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (out, len(png)))


if __name__ == "__main__":
    main()
