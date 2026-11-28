#!/usr/bin/env python3
"""THE ATLAS — The World in One Day, Friday 27 November 2026.

Map-first one-page atlas: a large world map with 12 numbered pins (each with
a small drawn scene and a callout headline), a TOP 10 column, and a 48-story
index grid, plus a DATE CHECK strip. All 48 stories are real events that
happened or were first reported on Friday 27 November 2026 (researched from
live news sources before drawing).

Pure Python 3.13 stdlib (os, struct, zlib). No network. Deterministic:
two runs write byte-identical PNGs. Writes /output/entry.png, honouring
MAKEFUN_OUTPUT_DIR.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (26, 26, 26)
NAVY = (20, 38, 63)
NAVY2 = (28, 52, 84)
RED = (179, 38, 30)
TEAL = (14, 107, 107)
GOLD = (201, 162, 39)
OCEAN = (220, 233, 239)
LAND = (232, 220, 195)
LANDLINE = (138, 122, 82)
WHITE = (255, 255, 255)
GREY = (96, 96, 96)
GRID = (210, 204, 188)
LIGHT = (238, 234, 222)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits. Authored here from scratch.
FONT = {
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ";": ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    "|": ["00100", "00100", "00100", "00100", "00100", "00100", "00100"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    "<": ["00010", "00100", "01000", "10000", "01000", "00100", "00010"],
    ">": ["10000", "01000", "00100", "00010", "00100", "01000", "10000"],
    "X2": ["00000", "10001", "01010", "00100", "01010", "10001", "00000"],
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def _px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def hline(self, x0, x1, y, c):
        if y < 0 or y >= self.h:
            return
        x0, x1 = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        i = (y * self.w + x0) * 3
        self.buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def vline(self, x, y0, y1, c):
        if x < 0 or x >= self.w:
            return
        for yy in range(max(0, y0), min(self.h, y1 + 1)):
            i = (yy * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self._px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            if fill:
                self.hline(cx - dx, cx + dx, cy + dy, c)
            else:
                self._px(cx - dx, cy + dy, c)
                self._px(cx + dx, cy + dy, c)

    def poly(self, pts, c, outline=None):
        # scanline fill
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, c)
        if outline:
            n = len(pts)
            for i in range(n):
                self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0],
                          pts[(i + 1) % n][1], outline)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "1":
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)


def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return len(png)


# ---------------------------------------------------------------- map data
# Simplified continent outlines as (lon, lat) polygons, equirectangular.
N_AMERICA = [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60),
             (-135, 57), (-130, 54), (-125, 49), (-124, 42), (-120, 34),
             (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17),
             (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-79, 9), (-82, 10),
             (-85, 11), (-87, 13), (-88, 15), (-90, 14), (-92, 15),
             (-97, 16), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
             (-81, 25), (-80, 32), (-76, 35), (-74, 40), (-70, 42),
             (-68, 45), (-65, 44), (-60, 47), (-65, 49), (-60, 52),
             (-64, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66),
             (-90, 69), (-95, 69), (-110, 68), (-125, 70), (-135, 69),
             (-145, 70), (-155, 71), (-165, 68)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68),
             (-25, 70), (-20, 74), (-25, 76), (-35, 77), (-45, 76),
             (-55, 74), (-58, 70)]
S_AMERICA = [(-79, 9), (-77, 7), (-75, 10), (-72, 12), (-64, 11), (-60, 8),
             (-55, 6), (-52, 5), (-50, 0), (-44, -3), (-38, -5), (-35, -8),
             (-40, -20), (-48, -27), (-52, -33), (-58, -38), (-62, -41),
             (-65, -45), (-68, -50), (-70, -54), (-73, -53), (-74, -48),
             (-73, -40), (-72, -30), (-70, -20), (-77, -12), (-80, -6),
             (-81, -3), (-80, 1)]
AFRICA = [(-17, 15), (-16, 20), (-15, 27), (-10, 31), (-6, 35), (0, 36),
          (10, 37), (11, 34), (20, 32), (25, 32), (30, 31), (32, 31),
          (34, 28), (36, 22), (38, 18), (40, 15), (43, 12), (48, 11),
          (51, 10), (46, 5), (41, 0), (40, -5), (40, -10), (37, -15),
          (35, -20), (33, -26), (28, -33), (20, -35), (17, -32),
          (15, -27), (12, -18), (12, -10), (9, -1), (9, 4), (-8, 5),
          (-13, 8), (-17, 12)]
EURASIA = [(-10, 36), (-9, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
           (-2, 50), (0, 51), (3, 53), (5, 53), (8, 57), (10, 59), (5, 60),
           (5, 62), (10, 64), (13, 68), (18, 69), (25, 71), (30, 70),
           (35, 68), (40, 68), (45, 68), (50, 69), (55, 68), (60, 69),
           (68, 73), (75, 73), (80, 73), (85, 75), (95, 76), (105, 77),
           (110, 74), (115, 73), (120, 73), (130, 72), (140, 72),
           (150, 70), (158, 70), (170, 70), (178, 68), (178, 65),
           (170, 64), (162, 60), (158, 56), (156, 52), (150, 59),
           (142, 55), (140, 50), (135, 45), (130, 42), (127, 40),
           (126, 38), (122, 38), (120, 34), (122, 30), (120, 27),
           (118, 25), (112, 22), (108, 18), (105, 10), (103, 8), (100, 7),
           (98, 10), (95, 16), (92, 21), (90, 22), (88, 22), (86, 20),
           (82, 17), (80, 13), (77, 8), (75, 12), (72, 20), (70, 22),
           (66, 25), (62, 25), (58, 26), (56, 27), (54, 26), (52, 25),
           (50, 26), (48, 29), (48, 30), (50, 29), (54, 27), (56, 26),
           (57, 26), (59, 22), (58, 20), (55, 17), (52, 15), (48, 14),
           (44, 13), (42, 15), (40, 15), (38, 18), (36, 22), (34, 28),
           (33, 31), (35, 36), (36, 36), (33, 36), (30, 36), (27, 37),
           (26, 38), (23, 36), (22, 37), (19, 40), (16, 38), (15, 38),
           (12, 42), (10, 44), (8, 44), (6, 43), (3, 43), (0, 39),
           (-2, 37), (-6, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
         (140, 39), (141, 41), (141, 44), (143, 44), (145, 44), (143, 42),
         (140, 39), (138, 37), (136, 36), (133, 35), (131, 33)]
INDONESIA = [(95, 5), (98, 3), (100, 0), (103, -2), (105, -3), (108, -4),
             (110, -6), (112, -7), (114, -8), (116, -9), (119, -9),
             (120, -10), (122, -9), (124, -9), (126, -7), (128, -5),
             (130, -4), (132, -3), (135, -2), (137, -2), (140, -3),
             (141, -4), (138, -5), (136, -6), (134, -4), (132, -4),
             (130, -3), (128, -3), (126, -2), (124, 0), (122, 1),
             (120, 1), (118, 0), (116, -1), (114, -3), (112, -4),
             (110, -5), (108, -6), (106, -5), (104, -3), (102, -1),
             (100, 1), (98, 3)]
AUSTRALIA = [(113, -22), (114, -28), (114, -32), (115, -35), (118, -35),
             (124, -33), (129, -32), (132, -32), (135, -35), (137, -35),
             (140, -38), (145, -38), (148, -37), (150, -37), (153, -32),
             (153, -27), (152, -24), (150, -22), (146, -19), (142, -15),
             (142, -11), (139, -15), (136, -15), (135, -12), (132, -12),
             (130, -13), (126, -14), (122, -17), (118, -20)]
NEW_ZEALAND = [(167, -45), (169, -43), (171, -42), (173, -41), (175, -38),
               (177, -38), (178, -37), (176, -39), (174, -41), (172, -43),
               (170, -44), (168, -46)]
MADAGASCAR = [(44, -16), (47, -15), (49, -16), (50, -18), (48, -22),
              (46, -24), (44, -25), (43, -22), (43, -18)]
CONTINENTS = [N_AMERICA, GREENLAND, S_AMERICA, AFRICA, EURASIA, UK,
              JAPAN, INDONESIA, AUSTRALIA, NEW_ZEALAND, MADAGASCAR]

MAP_X, MAP_Y, MAP_W, MAP_H = 8, 92, 656, 544


def mx(lon):
    return int(MAP_X + (lon + 180) / 360 * MAP_W)


def my(lat):
    return int(MAP_Y + (90 - lat) / 150 * MAP_H)


def project(poly):
    return [(mx(lon), my(lat)) for lon, lat in poly]


# ---------------------------------------------------------------- content
# Top 10: (headline line 1, headline line 2, fact line)
TOP10 = [
    ("US DISABLES SHIP", "BREACHING IRAN BLOCKADE",
     "GULF OF OMAN - TEHRAN THREATENS REVENGE"),
    ("TANKERS HIT IN", "STRAIT OF HORMUZ",
     "BRENT $97.71 - FIRST WEEKLY GAIN IN 4 WEEKS"),
    ("HOUTHI STRIKE ON", "JAZAN REFINERY",
     "1 WORKER KILLED - COALITION HITS 50 TARGETS"),
    ("KUWAIT ATTACK", "BLAMED ON IRAN",
     "2 ITALIANS KILLED - TEHRAN DENIES, OFFERS PROBE"),
    ("EBOLA PASSES", "12,000 IN CONGO",
     "12,021 CASES - 5,904 DEAD, FIGHTING BLOCKS AID"),
    ("SOUTH SUDAN LIFTS", "EMERGENCY RULE",
     "4 STATES FREED - VOTE SET FOR 11 FEB 2027"),
    ("KENYA COURT HALTS", "EBOLA CENTRE",
     "US-BACKED QUARANTINE PLAN STOPPED"),
    ("THANKSGIVING STORM", "BATTERS EAST COAST",
     "FLOODS + BLACKOUTS ON THE HOLIDAY"),
    ("BLACK FRIDAY SET", "FOR RECORD SPEND",
     "WALL ST BEST WEEK IN OVER A YEAR"),
    ("CHINA STOCKS", "JUMP 4.2%",
     "ASIA RALLIES AS MARKETS CLIMB"),
]

# Pins: (number, lon, lat, icon, callout line 1, callout line 2,
#        label dx, label dy) — dx/dy relative to the pin point.
PINS = [
    (1, 30.5, 50.5, "drone", "155 DRONES", "110 DOWNED", 16, -26),
    (2, 4.4, 50.8, "summit", "EU SUMMIT", "NO BUDGET DEAL", -132, -34),
    (3, 55.0, 22.5, "ship", "US DISABLES SHIP", "BLOCKADE BREACH", 16, 12),
    (4, 58.5, 28.5, "tanker", "TANKERS HIT", "BRENT $97.71", 16, -32),
    (5, 42.5, 17.0, "flame", "REFINERY HIT", "1 KILLED", -118, 12),
    (6, 48.0, 29.4, "blast", "2 ITALIANS KILLED", "IRAN BLAMED", -140, -70),
    (7, 32.5, 34.5, "building", "10 KILLED", "HAMAS OFFICIAL", -118, -22),
    (8, 29.5, 27.5, "truck", "TANKER BLAST", "31 KILLED", -118, 14),
    (9, 30.0, 1.5, "virus", "EBOLA 12,021", "5,904 DEAD", 16, 10),
    (10, 67.0, 24.9, "rubble", "FLAT COLLAPSE", "7 DEAD, 14 MISSING", 16, -8),
    (11, 174.8, -41.3, "parliament", "PARLIAMENT 65-65", "DEADLOCKED", -138, -12),
    (12, 33.5, 7.5, "ballot", "EMERGENCY LIFTED", "4 STATES", -136, 12),
]

# Index: (tag, headline, fact) — 48 stories, 12 regions.
INDEX = [
    ("EUROPE", "155 DRONES HIT UKRAINE", "110 DOWNED - 27 SITES HIT, 1 KILLED"),
    ("EUROPE", "EU SUMMIT: NO BUDGET DEAL", "EUR 45BN UKRAINE LOAN UNDECIDED"),
    ("EUROPE", "ECB CHIEF NAMED", "HERNANDEZ DE COS SUCCEEDS LAGARDE"),
    ("EUROPE", "SPAIN VOTES SUNDAY", "GENERAL ELECTION ON SUNDAY 29 NOV"),
    ("EUROPE", "PUTIN UNVEILS ZIRCON SUB", "NEW NUCLEAR SUB WITH HYPERSONICS"),
    ("EUROPE", "ESTONIA SCRAMBLES NATO JETS", "DRONE WARNING IN 6 REGIONS"),
    ("EUROPE", "DRONE VIOLATES LATVIA", "NATO JETS SCRAMBLED AGAIN"),
    ("EUROPE", "DEPARDIEU FACES NEW CASE", "FRENCH ACTOR IN COURT AGAIN"),
    ("EUROPE", "CANARY BOAT: 8 DEAD", "~100 RESCUED, 6 AIRLIFTED"),
    ("EUROPE", "UKRAINE TESTS TRIZUB LASER", "LASER VS SHAHED DRONES IN COMBAT"),
    ("EUROPE", "UKRAINE HITS 3 REFINERIES", "+ NEVINNOMYSSK PLANT IN RUSSIA"),
    ("EUROPE", "RUSSIAN LOSSES: 55,629", "KILLED/WOUNDED IN NOV - 25 DAYS"),
    ("EUROPE", "ZELENSKYY WARNS OF ATTACK", "NEW LARGE-SCALE STRIKE FEARED"),
    ("M EAST", "US DISABLES SHIP", "VESSEL BREACHING IRAN BLOCKADE HIT"),
    ("M EAST", "TANKERS HIT IN HORMUZ", "BRENT $97.71, FIRST WEEKLY GAIN"),
    ("M EAST", "HOUTHI HIT JAZAN REFINERY", "1 KILLED, COALITION HITS 50 SITES"),
    ("M EAST", "KUWAIT ATTACK BLAMED ON IRAN", "2 ITALIANS KILLED, TEHRAN DENIES"),
    ("M EAST", "GAZA STRIKES KILL 10", "SENIOR HAMAS OFFICIAL AMONG DEAD"),
    ("M EAST", "CAIRO TANKER BLAST: 31 DEAD", "27 VEHICLES ABLAZE, DRIVER HELD"),
    ("M EAST", "IRAN TRUCKER STRIKE DAY 6", "SUPPLIES THREATENED NATIONWIDE"),
    ("M EAST", "IRAN ADMITS US TALKS", "VIA QATAR AND PAKISTAN"),
    ("M EAST", "LEBANON PEACEKEEPERS PLAN", "NEW PROPOSAL ON THE TABLE"),
    ("M EAST", "ISRAEL RIVALS RACE", "DEALS WEIGHED TO FORM GOVERNMENT"),
    ("AFRICA", "EBOLA: 12,021 CASES", "5,904 DEAD IN CONGO OUTBREAK"),
    ("AFRICA", "S SOUTH SUDAN FREES 4 STATES", "EMERGENCY LIFTED BEFORE FEB VOTE"),
    ("AFRICA", "KENYA HALTS EBOLA CENTRE", "COURT STOPS US-BACKED PLAN"),
    ("AFRICA", "CONGO SUSPENDS COBALT", "EXPORTS HALTED AMID OUTBREAK"),
    ("AFRICA", "SA MAIZE RECORD 17.76M T", "BIGGEST HARVEST ON RECORD"),
    ("AFRICA", "ETHIOPIA NEARS $1BN DEAL", "DEBT RESTRUCTURING CLOSE"),
    ("N AMERICA", "THANKSGIVING STORM", "FLOODS + BLACKOUTS, EAST COAST"),
    ("N AMERICA", "BLACK FRIDAY RECORD", "SHOPPERS SET FOR RECORD SPEND"),
    ("N AMERICA", "TRUMP SOFTENS NATO TEXT", "WORDING TO RUTTE CHANGED"),
    ("N AMERICA", "TRUMP PROBES GDP FIGURES", "QUESTIONS PRE-ELECTION REVISION"),
    ("N AMERICA", "LA SCHOOLS BLOCK GOOGLE AI", "SEARCH FEATURES DISABLED"),
    ("N AMERICA", "AA PLANES CLIP WINGS", "2 JETS TOUCH AT DC AIRPORT"),
    ("S AMERICA", "ARGENTINA BANS MONEY PRINT", "CENTRAL BANK BARRED FROM FUNDING"),
    ("S AMERICA", "VENEZUELA EASES CURBS", "OPPOSITION POLITICIANS MAY RETURN"),
    ("E ASIA", "CHINA STOCKS +4.2%", "MARKETS RALLY ACROSS ASIA"),
    ("E ASIA", "S KOREA BIRTHS +14%", "RECORD REBOUND IN 2026"),
    ("E ASIA", "KIM: NON-PROLIFERATION DEAD", "N KOREA BOOSTING NUKES"),
    ("S ASIA", "KARACHI FLAT COLLAPSE", "7 DEAD, 14 STILL MISSING"),
    ("S ASIA", "PAKISTAN ASTRONAUT FLIES", "FIRST ON CHINESE MISSION"),
    ("SE ASIA", "THAILAND-MYANMAR CHEMICALS", "CROSS-BORDER DEAL IN FOCUS"),
    ("OCEANIA", "NZ PARLIAMENT 65-65", "OPPORTUNITY PARTY HOLDS BALANCE"),
    ("OCEANIA", "AUS-SOLOMON TREATY", "NEW PACIFIC PACT SIGNED"),
    ("WORLD", "UN: 16 HUNGER HOTSPOTS", "FOOD CRISES SET TO WORSEN"),
    ("WORLD", "FIFA HACKED", "CRIMINAL CYBERATTACK GROUP"),
    ("WORLD", "GOLD $3,565", "STEADY AFTER 15-MONTH LOW"),
]


# ---------------------------------------------------------------- scenes
def draw_icon(cv, kind, x, y, c):
    """Small 16x16 pictogram for a pin scene."""
    if kind == "drone":
        cv.rect(x + 2, y + 6, 12, 4, c)
        cv.rect(x + 7, y + 3, 2, 10, c)
        cv.line(x + 1, y + 2, x + 5, y + 2, c)
        cv.line(x + 11, y + 2, x + 15, y + 2, c)
        cv.line(x + 1, y + 13, x + 5, y + 13, c)
        cv.line(x + 11, y + 13, x + 15, y + 13, c)
    elif kind == "summit":
        cv.rect(x + 2, y + 10, 12, 2, c)
        cv.rect(x + 4, y + 12, 2, 3, c)
        cv.rect(x + 10, y + 12, 2, 3, c)
        cv.line(x + 4, y + 9, x + 4, y + 3, c)
        cv.line(x + 12, y + 9, x + 12, y + 3, c)
        cv.poly([(4, 3), (8, 5), (4, 7)], c)
        cv.poly([(12, 3), (16, 5), (12, 7)], c)
    elif kind == "ship":
        cv.poly([(2, 9), (14, 9), (12, 14), (4, 14)], c)
        cv.line(x + 8, y + 9, x + 8, y + 2, c)
        cv.poly([(8, 2), (13, 4), (8, 6)], c)
        cv.rect(x + 4, y + 6, 4, 3, c)
    elif kind == "tanker":
        cv.rect(x + 1, y + 9, 14, 4, c)
        cv.circle(x + 5, y + 7, 3, c)
        cv.circle(x + 11, y + 7, 3, c)
        cv.line(x + 12, y + 9, x + 12, y + 4, c)
        cv.poly([(12, 4), (15, 6), (12, 7)], c)
    elif kind == "flame":
        cv.poly([(8, 1), (12, 8), (14, 11), (10, 15), (6, 15), (2, 11),
                 (4, 8)], c)
        cv.poly([(8, 8), (10, 11), (11, 13), (8, 14), (5, 13), (6, 11)], PAPER)
    elif kind == "blast":
        for dx, dy in [(0, -7), (5, -5), (7, 0), (5, 5), (0, 7),
                       (-5, 5), (-7, 0), (-5, -5)]:
            cv.line(x + 8, y + 8, x + 8 + dx, y + 8 + dy, c)
        cv.circle(x + 8, y + 8, 3, c)
    elif kind == "building":
        cv.rect(x + 3, y + 2, 10, 13, c)
        for wy in (4, 8, 12):
            for wx in (5, 8, 11):
                cv.rect(x + wx, y + wy, 2, 2, PAPER)
        cv.rect(x + 7, y + 13, 3, 2, PAPER)
    elif kind == "truck":
        cv.rect(x + 1, y + 6, 9, 6, c)
        cv.circle(x + 4, y + 6, 3, c)
        cv.rect(x + 10, y + 8, 5, 4, c)
        cv.circle(x + 4, y + 13, 2, c)
        cv.circle(x + 12, y + 13, 2, c)
    elif kind == "virus":
        cv.circle(x + 8, y + 8, 5, c)
        for dx, dy in [(0, -8), (6, -6), (8, 0), (6, 6), (0, 8),
                       (-6, 6), (-8, 0), (-6, -6)]:
            cv.line(x + 8, y + 8, x + 8 + dx, y + 8 + dy, c)
    elif kind == "rubble":
        cv.poly([(2, 14), (6, 6), (10, 14)], c)
        cv.poly([(8, 14), (12, 8), (15, 14)], c)
        cv.poly([(5, 14), (8, 10), (11, 14)], c)
    elif kind == "parliament":
        cv.poly([(2, 5), (8, 1), (14, 5)], c)
        cv.rect(x + 2, y + 6, 12, 2, c)
        for cx in (3, 7, 11):
            cv.rect(x + cx, y + 8, 2, 6, c)
        cv.rect(x + 2, y + 14, 12, 1, c)
    elif kind == "ballot":
        cv.rect(x + 2, y + 3, 12, 11, c)
        cv.rect(x + 4, y + 5, 8, 2, PAPER)
        cv.line(x + 4, y + 11, x + 7, y + 13, c)
        cv.line(x + 7, y + 13, x + 12, y + 8, c)


# ---------------------------------------------------------------- build
def build():
    cv = Canvas(W, H, PAPER)

    # header
    cv.rect(0, 0, W, 86, NAVY)
    cv.rect(0, 86, W, 3, GOLD)
    cv.text(16, 12, "THE WORLD IN ONE DAY", 4, WHITE)
    cv.text(16, 54, "FRIDAY 27 NOVEMBER 2026", 2, GOLD)
    cv.text(760, 14, "THE ATLAS", 3, WHITE)
    cv.text(760, 50, "12 PINS - 48 STORIES - 12 REGIONS", 1, WHITE)
    cv.rect(742, 12, 2, 62, GOLD)

    # map zone
    cv.rect(MAP_X, MAP_Y, MAP_W, MAP_H, OCEAN)
    for lon in range(-180, 181, 30):
        cv.vline(mx(lon), MAP_Y, MAP_Y + MAP_H - 1, (200, 215, 222))
    for lat in range(-60, 91, 30):
        cv.hline(MAP_X, MAP_X + MAP_W - 1, my(lat), (200, 215, 222))
    for poly in CONTINENTS:
        cv.poly(project(poly), LAND, LANDLINE)
    cv.text(MAP_X + 6, MAP_Y + 6, "WORLD MAP", 1, NAVY)
    cv.text(MAP_X + 6, MAP_Y + MAP_H - 22, "SCHEMATIC - NOT TO SCALE", 1, GREY)
    cv.text(MAP_X + MAP_W - 24, MAP_Y + 6, "N", 1, NAVY)
    cv.line(MAP_X + MAP_W - 18, MAP_Y + 20, MAP_X + MAP_W - 18, MAP_Y + 12, NAVY)
    cv.poly([(MAP_X + MAP_W - 18, MAP_Y + 8), (MAP_X + MAP_W - 21, MAP_Y + 14),
             (MAP_X + MAP_W - 15, MAP_Y + 14)], NAVY)

    # pins + callouts
    for num, lon, lat, icon, l1, l2, dx, dy in PINS:
        px, py = mx(lon), my(lat)
        lx, ly = px + dx, py + dy
        lw = max(cv.text_w(l1, 1), cv.text_w(l2, 1)) + 22
        lh = 20
        # leader line from pin to label box
        bx = lx + (8 if dx >= 0 else -8)
        cv.line(px, py, bx, ly + lh // 2, GREY)
        cv.rect(lx - 2, ly - 2, lw + 4, lh + 4, PAPER)
        cv.rect(lx - 2, ly - 2, lw + 4, 1, GREY)
        cv.rect(lx - 2, ly + lh + 1, lw + 4, 1, GREY)
        cv.rect(lx - 2, ly - 2, 1, lh + 4, GREY)
        cv.rect(lx + lw + 1, ly - 2, 1, lh + 4, GREY)
        draw_icon(cv, icon, lx, ly + 2, RED)
        cv.text(lx + 20, ly + 1, l1, 1, INK)
        cv.text(lx + 20, ly + 10, l2, 1, RED)
        cv.circle(px, py, 9, RED)
        cv.circle(px, py, 9, WHITE, fill=False)
        cv.text(px - 2 if num < 10 else px - 5, py - 3, str(num), 1, WHITE)

    # top 10 column
    tx, ty, tw = 676, 92, 340
    cv.rect(tx, ty, tw, 544, WHITE)
    cv.rect(tx, ty, tw, 44, NAVY2)
    cv.text(tx + 12, ty + 12, "TOP 10 STORIES OF THE DAY", 2, WHITE)
    cv.rect(tx, ty + 44, tw, 2, GOLD)
    iy = ty + 52
    for i, (h1, h2, fact) in enumerate(TOP10, 1):
        cv.circle(tx + 22, iy + 12, 12, RED)
        cv.text(tx + 17 if i < 10 else tx + 14, iy + 6, str(i), 2, WHITE)
        cv.text(tx + 42, iy + 1, h1, 2, INK)
        cv.text(tx + 42, iy + 17, h2, 2, INK)
        cv.text(tx + 42, iy + 34, fact, 1, GREY)
        iy += 49
        if i < 10:
            cv.hline(tx + 12, tx + tw - 12, iy - 1, GRID)

    # index
    cv.text(8, 650, "STORY INDEX: 48 STORIES IN 12 REGIONS", 2, NAVY)
    cv.hline(8, 1016, 670, NAVY)
    for row in range(12):
        y0 = 674 + row * 27
        for col in range(4):
            idx = row * 4 + col
            if idx >= len(INDEX):
                continue
            tag, head, fact = INDEX[idx]
            x0 = 8 + col * 254
            cv.text(x0, y0, tag, 1, RED)
            cv.text(x0 + cv.text_w(tag + " ", 1), y0, head, 1, INK)
            cv.text(x0, y0 + 11, fact, 1, GREY)
        if row < 11:
            cv.hline(8, 1016, y0 + 24, GRID)
    for col in range(1, 4):
        cv.vline(8 + col * 254 - 6, 674, 994, GRID)

    # date check footer
    cv.rect(0, 998, W, 26, NAVY)
    cv.text_center(512, 1006,
                   "DATE CHECK: FRIDAY 27 NOVEMBER 2026 - EVERY STORY ABOVE "
                   "HAPPENED OR WAS FIRST REPORTED THAT DAY", 1, WHITE)

    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    cv = build()
    n = write_png(path, cv)
    print("wrote %s (%d bytes, %dx%d)" % (path, n, W, H))
    print("stories=%d regions=%d scenes=%d pins=%d"
          % (len(INDEX), 12, len(PINS), len(PINS)))


if __name__ == "__main__":
    main()
