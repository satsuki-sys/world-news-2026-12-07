#!/usr/bin/env python3
"""World News -- Monday 7 December 2026.

Draws a newspaper front page summing up the world's news of Monday
7 December 2026 and writes it to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png).

Pure Python 3.13 standard library: a hand-written 5x7 bitmap font, a
zlib/struct PNG encoder, and flat RGB drawing primitives. No network,
no randomness, no clock, so two runs write identical bytes.

The facts baked in here were researched from news first reported on
Monday 7 December 2026:

  Lead    Two tankers on fire after hitting mines in the Strait of
          Hormuz, Iran says (Agence France-Presse).
  Israel  Gadi Eisenkot says he has formed a government and has the
          votes to become prime minister, ending the Netanyahu era;
          a confidence vote is expected (Reuters).
  USA     Senate Democrat Chuck Schumer says he will not seek
          re-election in 2028.
  Pakistan  Deadly attack on a copper and gold mine camp; workers
          killed and taken hostage (Associated Press).
  DR Congo  Fighting derails the Ebola response; two supply workers
          killed in an attack, the WHO chief says (UN News).
  Australia  Meta says the social media ban has removed more than
          1.5 million teen accounts.
  Football  Premier League ruling: Manchester City leaders knew of a
          scheme to inflate revenues.
  Europe  Marine Le Pen meets Giorgia Meloni in Rome on European ties.
  Nigeria  Death toll from attacks in central Nigeria rises to 80.
  Sport   49ers beat the Giants; Bears win a seventh straight.
          Chess: Gukesh v Sindarov, World Championship game 10,
          ends in a draw.
"""

import os
import struct
import zlib

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 36

PAPER = (253, 248, 238)   # newsprint
INK = (17, 17, 17)
RED = (176, 32, 32)
BLUE = (28, 77, 143)
SEA = (36, 90, 140)
WAVE = (120, 170, 210)
FLAME = (224, 122, 26)
EMBER = (250, 200, 60)
GREY = (110, 110, 110)
FAINT = (232, 226, 214)
HULL = (40, 40, 44)
DECK = (200, 60, 40)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, one row per string, '#' lit. Uppercase + digits +
# the punctuation the copy needs.

def _g(*rows):
    return rows

GLYPHS = {
    "A": _g("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": _g("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": _g("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": _g("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": _g("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": _g("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": _g("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": _g("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": _g("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": _g("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": _g("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": _g("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": _g("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": _g("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": _g("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": _g("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": _g("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": _g("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": _g("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": _g("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": _g("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": _g("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": _g("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": _g("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": _g("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": _g("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": _g("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": _g("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": _g("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": _g("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": _g("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": _g("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": _g("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": _g("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": _g("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": _g("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": _g("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": _g("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": _g("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": _g("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": _g("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": _g("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": _g("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": _g("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": _g("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": _g("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": _g("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": _g("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": _g("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": _g("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "+": _g("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": _g("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": _g("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': _g("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": _g("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}

BLANK = GLYPHS[" "]
CHAR_W = 6  # glyph 5 + 1 spacing, in font units


def glyph_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap_lines(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            if line and len(line) + 1 + len(word) > max_chars:
                out.append(line)
                line = word
            else:
                line = line + " " + word if line else word
        if line:
            out.append(line)
    return out


# ---------------------------------------------------------------- canvas

class Page:
    """A flat RGB canvas with text and shape helpers."""

    def __init__(self):
        self.buf = bytearray(PAGE_W * PAGE_H * 3)
        for i in range(PAGE_W * PAGE_H):
            self.buf[i * 3] = PAPER[0]
            self.buf[i * 3 + 1] = PAPER[1]
            self.buf[i * 3 + 2] = PAPER[2]

    def fill(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(PAGE_W, x + w), min(PAGE_H, y + h)
        for yy in range(y0, y1):
            base = yy * PAGE_W * 3
            for xx in range(x0, x1):
                o = base + xx * 3
                self.buf[o], self.buf[o + 1], self.buf[o + 2] = color

    def rule(self, x, y, w, color, thick=1):
        self.fill(x, y, w, thick, color)

    def put_text(self, x, y, text, scale, color):
        cx = x
        for ch in text.upper():
            rows = GLYPHS.get(ch, BLANK)
            for r in range(7):
                row = rows[r]
                for c in range(5):
                    if row[c] == "1":
                        self.fill(cx + c * scale, y + r * scale, scale, scale, color)
            cx += CHAR_W * scale
        return cx

    def centred(self, y, text, scale, color, x0=0, x1=PAGE_W):
        w = glyph_width(text, scale)
        self.put_text(x0 + (x1 - x0 - w) // 2, y, text, scale, color)

    def block(self, x, y, text, scale, color, max_chars, leading=None):
        """Wrapped paragraph; returns the y just below the last line."""
        if leading is None:
            leading = 9 * scale
        yy = y
        for line in wrap_lines(text, max_chars):
            self.put_text(x, yy, line, scale, color)
            yy += leading
        return yy

    def flame(self, x, y, w, h, color):
        """Upward triangle: wide at the base, apex at the top."""
        for r in range(h):
            half = (w // 2) * r // h
            self.fill(x + w // 2 - half, y + r, 2 * half + 1, 1, color)

    def bow(self, x, y, w, h, color):
        """Right-pointing triangle: full height at the left, apex right."""
        for col in range(w):
            hh = h * (w - col) // w
            self.fill(x + col, y + (h - hh) // 2, 1, hh, color)


def encode_png(page):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", PAGE_W, PAGE_H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(PAGE_H):
        raw.append(0)
        raw += page.buf[yy * PAGE_W * 3:(yy + 1) * PAGE_W * 3]
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


# ---------------------------------------------------------------- stories

def story(page, x, y, width, kicker, headline, body, head_scale=3):
    """One kicker + headline + body block. Returns the y below it."""
    page.put_text(x, y, kicker, 2, RED)
    y += 26
    head_chars = max(8, width // (CHAR_W * head_scale))
    for line in wrap_lines(headline, head_chars):
        page.put_text(x, y, line, head_scale, INK)
        y += 9 * head_scale
    y += 4
    return page.block(x, y, body, 2, INK, max(10, width // 12), leading=17)


def tanker_scene(page, x, y, w, h):
    """A tanker on fire on a strip of sea. Everything stays inside
    the (x, y, w, h) box."""
    sea_y = y + 104
    page.fill(x, sea_y, w, h - 104, SEA)
    for i, wy in enumerate((sea_y + 12, sea_y + 30, sea_y + 48)):
        off = (i * 37) % 60
        page.rule(x + off, wy, w - off, WAVE, 3)
    hull_y = sea_y - 26
    page.fill(x + 40, hull_y, w - 110, 26, HULL)
    page.bow(x + w - 70, hull_y, 70, 26, HULL)
    page.fill(x + 70, hull_y - 22, w - 200, 22, DECK)
    page.fill(x + 90, hull_y - 44, 34, 22, DECK)
    # Flames rise from the deck but stay inside the box.
    page.flame(x + 150, hull_y - 72, 46, 50, FLAME)
    page.flame(x + 215, hull_y - 56, 36, 34, FLAME)
    page.flame(x + 265, hull_y - 78, 52, 56, RED)
    page.flame(x + 195, hull_y - 46, 30, 24, EMBER)


# ---------------------------------------------------------------- layout

def build():
    p = Page()
    right = PAGE_W - MARGIN

    # Masthead.
    p.centred(20, "THE WORLD TODAY", 7, INK)
    p.rule(MARGIN, 86, right - MARGIN, INK, 4)
    p.rule(MARGIN, 94, right - MARGIN, INK, 2)
    p.centred(106, "MONDAY 7 DECEMBER 2026", 4, RED)
    p.centred(140, "THE WORLD'S NEWS IN ONE PAGE", 2, GREY)
    p.rule(MARGIN, 164, right - MARGIN, INK, 2)

    # Lead story, left; Israel + USA, right.
    y = 182
    p.put_text(MARGIN, y, "STRAIT OF HORMUZ", 2, RED)
    y += 26
    for line in ("TANKERS ABLAZE AFTER", "HITTING MINES"):
        p.put_text(MARGIN, y, line, 4, INK)
        y += 38
    y += 6
    y = p.block(
        MARGIN, y,
        "Two tankers are on fire after hitting mines in the Strait of "
        "Hormuz, Iran says, in the day's gravest flashpoint on the "
        "world's busiest oil waterway.",
        2, INK, 46, leading=17,
    )
    y += 12
    tanker_scene(p, MARGIN, y, 560, 170)
    lead_bottom = y + 170

    rx = 640
    ry = story(
        p, rx, 182, right - rx,
        "ISRAEL",
        "EISENKOT SAYS HE HAS FORMED A GOVERNMENT",
        "Ex-army chief Gadi Eisenkot says he has the votes to become "
        "prime minister and end the Netanyahu era. A confidence vote "
        "is expected.",
    )
    p.rule(rx, ry + 12, right - rx, FAINT, 2)
    ry += 30
    ry = story(
        p, rx, ry, right - rx,
        "UNITED STATES",
        "SCHUMER WILL NOT SEEK RE-ELECTION",
        "Senate Democrat Chuck Schumer says he will not run again in "
        "2028.",
    )
    right_bottom = ry

    # Divider, then two rows of three stories.
    div = max(lead_bottom, right_bottom) + 16
    p.rule(MARGIN, div, right - MARGIN, INK, 2)
    cols = [MARGIN, 356, 676]
    col_w = 284
    my = div + 18
    ends = []
    ends.append(story(
        p, cols[0], my, col_w,
        "PAKISTAN",
        "DEADLY ATTACK ON MINE CAMP",
        "Gunmen storm a copper and gold mine camp. Workers are killed "
        "and taken hostage.",
    ))
    ends.append(story(
        p, cols[1], my, col_w,
        "DR CONGO",
        "EBOLA RESPONSE DERAILED BY FIGHTING",
        "Fighting halts the Ebola response; two supply workers are "
        "killed, the WHO chief says.",
    ))
    ends.append(story(
        p, cols[2], my, col_w,
        "AUSTRALIA",
        "1.5M TEEN ACCOUNTS REMOVED",
        "Meta says the social media ban has removed more than 1.5 "
        "million teen accounts.",
    ))
    div2 = max(ends) + 14
    p.rule(MARGIN, div2, right - MARGIN, FAINT, 2)
    ly = div2 + 16
    ends = []
    ends.append(story(
        p, cols[0], ly, col_w,
        "FOOTBALL",
        "CITY RULING: CHIEFS KNEW OF SCHEME",
        "The Premier League says City leaders knew revenues were "
        "inflated.",
    ))
    ends.append(story(
        p, cols[1], ly, col_w,
        "EUROPE",
        "LE PEN MEETS MELONI IN ROME",
        "France's Le Pen and Italy's Meloni hold talks on European "
        "ties ahead of elections.",
    ))
    ends.append(story(
        p, cols[2], ly, col_w,
        "NIGERIA",
        "DEATH TOLL IN CENTRAL ATTACKS RISES TO 80",
        "The toll from attacks in central Nigeria climbs to 80.",
    ))

    # Sport strip at the foot.
    sy = max(ends) + 18
    p.fill(MARGIN, sy, right - MARGIN, 48, INK)
    p.put_text(MARGIN + 14, sy + 8,
               "SPORT: 49ERS BEAT GIANTS; BEARS WIN SEVENTH STRAIGHT",
               2, EMBER)
    p.put_text(MARGIN + 14, sy + 28,
               "CHESS: GUKESH-SINDAROV GAME 10 ENDS IN A DRAW",
               2, PAPER)
    return p


def main():
    page = build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png(page))
    print("wrote", path)


if __name__ == "__main__":
    main()
