"""ONE DAY ON EARTH - v2 "Spain Decides".

Sums up the world news of Sunday 29 November 2026 in one 1024x1024 PNG:
45 stories, 12 regions, masthead + 4 picture leads + BY THE NUMBERS strip
+ 10 pictured stories + numbered list 15-45 + world map + UTC timeline.

Python 3.13 stdlib + Pillow only. No network, no clock, fixed seed, so two
runs write byte-identical output. If Pillow cannot be imported, the bundled
entry.png next to this file is copied to the output instead (never a blank).
"""

import os
import random
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont

    PIL_OK = True
except Exception:  # pragma: no cover - exercised by the no-PIL test
    PIL_OK = False

W, H = 1024, 1024
SEED = 20261129
GRAIN_POINTS = 60000

BLACK = (17, 17, 17)
GOLD = (200, 144, 26)
GOLD_DK = (160, 110, 12)
CREAM = (246, 240, 225)
PAPER = (250, 246, 235)
INK = (26, 26, 26)
GREY = (90, 86, 76)
RED = (178, 34, 34)
BLUE = (30, 80, 140)
TEAL = (14, 110, 105)
GREEN = (34, 120, 60)
LINE = (210, 200, 180)

_SERIF_B = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]
_SERIF = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
]
_SANS_B = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
_SANS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]

_FONT_CACHE = {}


def _font(paths, size):
    key = (paths[0], size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    for path in paths:
        try:
            fnt = ImageFont.truetype(path, size)
            _FONT_CACHE[key] = fnt
            return fnt
        except Exception:
            continue
    try:
        fnt = ImageFont.load_default(size=size)
    except Exception:
        fnt = ImageFont.load_default()
    _FONT_CACHE[key] = fnt
    return fnt


def serif_b(size):
    return _font(_SERIF_B, size)


def serif(size):
    return _font(_SERIF, size)


def sans_b(size):
    return _font(_SANS_B, size)


def sans(size):
    return _font(_SANS, size)


def wrap(text, font, width, max_lines=None):
    """Greedy word wrap; optionally cap lines with an ellipsis."""
    lines = []
    cur = ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if not cur or font.getlength(trial) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and font.getlength(lines[-1] + " ...") > width and len(lines[-1]) > 1:
            lines[-1] = lines[-1][:-1]
        if lines:
            lines[-1] = lines[-1].rstrip() + " ..."
    return lines


def fit_font(paths, text, width, start, minimum):
    """Largest font size (start..minimum) under which text fits width."""
    size = start
    while size > minimum:
        fnt = _font(paths, size)
        if fnt.getlength(text) <= width:
            return fnt
        size -= 1
    return _font(paths, minimum)


def scene_spain(d, x, y, w, h):
    """Seat bars: PP 133, PSOE 115, Vox 52, with the 176 majority line."""
    d.rectangle([x, y, x + w, y + h], fill=(233, 224, 202))
    d.rectangle([x, y, x + w, y + 2], fill=GOLD_DK)
    base = y + h - 16
    bars = [("PP 133", 133, BLUE), ("PSOE 115", 115, RED), ("VOX 52", 52, GREEN)]
    bx = x + 18
    for label, seats, colour in bars:
        bh = int(28 * seats / 133)
        d.rectangle([bx, base - bh, bx + 52, base], fill=colour)
        d.text((bx + 26, base + 2), label, font=sans_b(9), fill=INK, anchor="ma")
        bx += 66
    # majority line above the tallest bar, label at the top right
    my = base - 34
    d.line([x + 10, my, x + w - 10, my], fill=GOLD_DK, width=2)
    d.text((x + w - 12, my - 11), "176 MAJORITY", font=sans_b(9), fill=GOLD_DK,
           anchor="ra")
    d.text((x + 232, y + 24), "RIGHT BLOC 187", font=sans_b(11), fill=INK)
    d.text((x + 232, y + 40), "with UPN - past majority", font=sans(10),
           fill=GREY)
    # Spanish flag stripes, bottom right, clear of every label
    fx, fy, fw = x + w - 96, y + h - 24, 88
    d.rectangle([fx, fy, fx + fw, fy + 5], fill=RED)
    d.rectangle([fx, fy + 5, fx + fw, fy + 11], fill=(240, 200, 40))
    d.rectangle([fx, fy + 11, fx + fw, fy + 16], fill=RED)


def scene_quake(d, x, y, w, h):
    """LA skyline, a red fault crack, and the sea at the bottom."""
    d.rectangle([x, y, x + w, y + h], fill=(208, 220, 232))
    rng = random.Random(7)
    bx = x + 10
    while bx < x + w - 24:
        bw = rng.randint(20, 34)
        bh = rng.randint(18, 42)
        d.rectangle([bx, y + h - 16 - bh, bx + bw, y + h - 16], fill=(70, 80, 95))
        d.rectangle([bx + 4, y + h - 16 - bh + 5, bx + bw - 4, y + h - 16 - bh + 9],
                    fill=(240, 210, 110))
        bx += bw + 5
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(120, 110, 95))
    cx = x + w // 2 + 40
    crack = [(cx, y + 4), (cx - 9, y + 18), (cx + 7, y + 30),
             (cx - 7, y + 44), (cx + 5, y + h - 14)]
    d.line(crack, fill=RED, width=3)
    for i in range(2):
        yy = y + h - 9 + i * 4
        d.line([(x + 8, yy), (x + 40, yy - 3), (x + 72, yy), (x + 104, yy - 3),
                (x + 136, yy)], fill=BLUE, width=1)
    # label card on top, so the text never sits on the buildings
    d.rectangle([x + 6, y + 4, x + 164, y + 36], fill=(225, 232, 240),
                outline=(150, 160, 175))
    d.text((x + 12, y + 7), "M5.0", font=sans_b(16), fill=RED)
    d.text((x + 12, y + 24), "MANHATTAN BEACH", font=sans_b(9), fill=INK)


def scene_myanmar(d, x, y, w, h):
    """Golden pagoda tiers under grey smoke."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 205))
    cx = x + 92
    d.rectangle([cx - 52, y + h - 14, cx + 52, y + h - 6], fill=(120, 95, 60))
    d.polygon([(cx - 44, y + h - 14), (cx + 44, y + h - 14), (cx + 30, y + h - 26),
               (cx - 30, y + h - 26)], fill=GOLD_DK)
    d.polygon([(cx - 30, y + h - 26), (cx + 30, y + h - 26), (cx + 18, y + h - 38),
               (cx - 18, y + h - 38)], fill=GOLD)
    d.polygon([(cx - 18, y + h - 38), (cx + 18, y + h - 38), (cx, y + h - 56)],
              fill=GOLD_DK)
    d.line([cx, y + h - 56, cx, y + h - 62], fill=GOLD_DK, width=2)
    # smoke puffs, right side
    for sx, sy, sr in [(x + 250, y + 14, 12), (x + 278, y + 26, 16),
                       (x + 310, y + 12, 11), (x + 340, y + 30, 14)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(150, 145, 135))
    d.text((x + 240, y + h - 20), "3 DAYS - 60+ DEAD", font=sans_b(10), fill=RED)


def scene_taiwan(d, x, y, w, h):
    """Green island in a blue strait, ballot box, warplanes above."""
    d.rectangle([x, y, x + w, y + h], fill=(200, 222, 235))
    d.polygon([(x + 60, y + h - 8), (x + 52, y + 30), (x + 78, y + 12),
               (x + 108, y + 18), (x + 118, y + 44), (x + 96, y + h - 8)],
              fill=GREEN)
    d.text((x + 62, y + h - 22), "TAIWAN", font=sans_b(9), fill=(255, 255, 255))
    # ballot box
    bx, by = x + 250, y + 18
    d.rectangle([bx, by + 10, bx + 74, by + 44], fill=(255, 255, 255),
                outline=INK, width=2)
    d.rectangle([bx + 14, by, bx + 60, by + 12], fill=RED)
    d.text((bx + 37, by + 18), "62% YES", font=sans_b(11), fill=RED, anchor="ma")
    # warplanes: small grey deltas
    for px, py in [(x + 360, y + 10), (x + 396, y + 22), (x + 428, y + 8)]:
        d.polygon([(px, py), (px + 18, py + 5), (px, py + 10), (px + 5, py + 5)],
                  fill=(90, 95, 105))
    d.text((x + 352, y + h - 20), "33 PLANES - 8 SHIPS", font=sans_b(10),
           fill=INK)


def fit_text(draw, text, font, width, x, y, fill):
    """Draw text on one line, trimming with an ellipsis if it overflows."""
    if font.getlength(text) > width:
        while text and font.getlength(text + " ...") > width:
            text = text[:-1]
        text = text.rstrip() + " ..."
    draw.text((x, y), text, font=font, fill=fill)
    return text


SCENES = [scene_spain, scene_quake, scene_myanmar, scene_taiwan]


def _star(d, cx, cy, r, colour, points=8):
    import math

    pts = []
    for i in range(points * 2):
        ang = math.pi * i / points - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=colour)


def icon(d, num, x, y, s=38):
    """Small pictogram for pictured stories 5-14, in a tinted square."""
    d.rectangle([x, y, x + s, y + s], fill=(235, 228, 210), outline=LINE)
    cx, cy = x + s // 2, y + s // 2
    if num == 5:  # blast
        _star(d, cx, cy, 15, (230, 120, 30))
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 240, 180))
    elif num == 6:  # tennis ball
        d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(170, 200, 60),
                  outline=(90, 120, 20), width=2)
        d.arc([cx - 13, cy - 13, cx + 2, cy + 13], 300, 60, fill=(255, 255, 255),
              width=2)
        d.arc([cx - 2, cy - 13, cx + 13, cy + 13], 120, 240, fill=(255, 255, 255),
              width=2)
    elif num == 7:  # chessboard + knight glyph
        for r in range(2):
            for c in range(2):
                if (r + c) % 2 == 0:
                    d.rectangle([x + 6 + c * 13, y + 6 + r * 13,
                                 x + 19 + c * 13, y + 19 + r * 13], fill=INK)
        d.text((cx, cy - 2), "\u265e", font=sans_b(20), fill=RED, anchor="mm")
    elif num == 8:  # stripes
        for i, col in enumerate([INK, (255, 255, 255), GREEN, RED]):
            d.rectangle([x + 6, y + 7 + i * 6, x + s - 6, y + 13 + i * 6], fill=col)
    elif num == 9:  # tanker + mine
        d.polygon([(x + 5, y + 22), (x + s - 5, y + 22), (x + s - 10, y + 30),
                   (x + 10, y + 30)], fill=(60, 60, 70))
        d.rectangle([x + 12, y + 12, x + 20, y + 22], fill=(60, 60, 70))
        _star(d, x + s - 9, y + 10, 6, RED, points=6)
        d.line([(x + 5, y + 33), (x + s - 5, y + 33)], fill=BLUE, width=2)
    elif num == 10:  # drone
        d.line([(cx - 10, cy - 10), (cx + 10, cy + 10)], fill=INK, width=2)
        d.line([(cx - 10, cy + 10), (cx + 10, cy - 10)], fill=INK, width=2)
        for px, py in [(cx - 10, cy - 10), (cx + 10, cy - 10),
                       (cx - 10, cy + 10), (cx + 10, cy + 10)]:
            d.ellipse([px - 4, py - 4, px + 4, py + 4], outline=INK, width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
    elif num == 11:  # cloud + bolt
        d.ellipse([x + 6, y + 12, x + 22, y + 26], fill=(150, 170, 200))
        d.ellipse([x + 16, y + 8, x + 32, y + 26], fill=(150, 170, 200))
        d.polygon([(cx + 2, y + 20), (cx - 4, y + 32), (cx + 1, y + 32),
                   (cx - 2, y + 40), (cx + 6, y + 28), (cx + 1, y + 28)],
                  fill=(240, 200, 40))
    elif num == 12:  # star of david
        d.polygon([(cx, cy - 13), (cx + 12, cy + 8), (cx - 12, cy + 8)],
                  outline=BLUE, width=2)
        d.polygon([(cx, cy + 13), (cx + 12, cy - 8), (cx - 12, cy - 8)],
                  outline=BLUE, width=2)
    elif num == 13:  # flag + drones downed
        d.rectangle([x + 6, y + 10, x + s - 6, y + 19], fill=BLUE)
        d.rectangle([x + 6, y + 19, x + s - 6, y + 28], fill=(240, 200, 40))
        d.line([(x + 8, y + 32), (x + 14, y + 26)], fill=RED, width=2)
        d.line([(x + 14, y + 32), (x + 8, y + 26)], fill=RED, width=2)
        d.line([(x + 24, y + 32), (x + 30, y + 26)], fill=RED, width=2)
        d.line([(x + 30, y + 32), (x + 24, y + 26)], fill=RED, width=2)
    elif num == 14:  # rising chart
        d.line([(x + 6, y + 30), (x + 14, y + 22), (x + 22, y + 25),
                (x + 32, y + 10)], fill=GREEN, width=3)
        d.polygon([(x + 32, y + 10), (x + 26, y + 10), (x + 32, y + 16)],
                  fill=GREEN)


# (num, kicker, headline, body1, body2, source, tag)
LEADS = [
    (1, "SPAIN \u2022 ELECTION RESULT", "PP + VOX WIN SPAIN",
     "PP 133 seats, PSOE 115, Vox 52 (98% counted, RTVE): right bloc 187 "
     "with UPN, past the 176 majority. Sanchez concedes, calls Feijoo.",
     "Turnout 78.8%, highest since 1982. Vox enters national government, "
     "first time since Franco.",
     "REUTERS / RTVE", "RESULTS IN \u2014 98% COUNTED"),
    (2, "LOS ANGELES \u2022 EARTHQUAKE", "LA QUAKE: M5.0",
     "M5.0 off Manhattan Beach, Sat 09:30 PT, ~40 aftershocks, largest 4.5. "
     "Chevron El Segundo safety flaring \u2014 not an explosion.",
     "LAX Terminal 7 windows shattered. No major damage, no injuries "
     "reported.",
     "USGS / REUTERS", "SAT 28 NOV"),
    (3, "MYANMAR \u2022 AIRSTRIKES", "MYANMAR STRIKES",
     "Wedding venue in Moe Bye: 21 killed incl. 5 children. Mrauk-U market "
     "~9\u201310 killed. School Thu: 29\u201330 killed. 60+ dead in 3 days.",
     "A week after the ICJ genocide finding. Tolls witness-reported.",
     "AFP / BBC", "REPORTED \u2014 UNVERIFIED"),
    (4, "TAIWAN \u2022 ELECTION + REFERENDUM", "TAIWAN VOTES",
     "KMT wins 11 of 22 mayor/county posts, DPP 10. Nuclear referendum "
     "PASSES 62%: 7,434,677 yes vs 4,557,768 no.",
     "China sends 33 warplanes + 8 warships around the island as results "
     "land.",
     "REUTERS / AP", "RESULTS IN"),
]

NUMBERS = [
    ("133", "PP SEATS"),
    ("187", "RIGHT BLOC"),
    ("78.8%", "TURNOUT, SPAIN"),
    ("3-2", "SINDAROV LEADS"),
    ("2-1", "ITALY DAVIS CUP"),
    ("1,017", "DRONES DOWNED"),
    ("34", "DEAD, ECUADOR FLOODS"),
    ("$13.1bn", "BLACK FRIDAY"),
]

# (num, region, headline, body, source)
PICTURED = [
    (5, "AFGHANISTAN", "Kunar blast: 10 killed",
     "Most of them children, ~110 hurt. Funerals held Saturday.", "AP"),
    (6, "TENNIS", "Italy wins Davis Cup 2-1",
     "Musetti/Vavassori win decider 6-2 7-5; 4th straight title.",
     "ATP"),
    (7, "CHESS", "Sindarov strikes first, 3-2",
     "Game 5, 47 moves: Gukesh blunders 31...Qd2. First decisive game.",
     "FIDE"),
    (8, "GAZA", "Gaza: stabilisation force pilot",
     "Israel OKs pilot force; funerals Sat for 2 MSF staff, toll 17.",
     "MSF"),
    (9, "HORMUZ", "Hormuz: 2 tankers hit",
     "IRGC: tankers hit mines near Khasab; drone claim unconfirmed.",
     "REUTERS"),
    (10, "KUWAIT", "Kuwait: 2 technicians dead",
     "Italians Saccoccio, 65, and Lo Russo, 36, killed by debris.", "AP"),
    (11, "CYBER", "Cloud One breach",
     "Hackers hit USAF flagship cloud platform: Microsoft, Amazon.",
     "REUTERS"),
    (12, "ISRAEL", "Netanyahu-Eisenkot talks fail",
     "Eisenkot rejects unity offer; rotation was Eisenkot first.",
     "NYT"),
    (13, "UKRAINE", "Ukraine: 1,017 drones downed",
     "Russia: 1,017 downed, 19 regions; 10+ killed. Kyiv curbs media.",
     "REUTERS"),
    (14, "MARKETS", "Black Friday: $13.1bn",
     "FRI 27 NOV sales, reported Sat: online +11.1%. S&P +1.6%.",
     "ADOBE"),
]

# List 15-45, one line each (condensed to fit a single column line).
LIST_ITEMS = [
    "Costa Rica bars UN rapporteur Albanese after 2-night hold.",
    "NZ: coalition 65/130, one short; Opportunity kingmaker.",
    "Germany passes record EUR 556bn 2027 budget, 317-260.",
    "Victoria: Liberals end 12 years of Labor; Wilson premier.",
    "Kenya: Mackenzie guilty over 123 Shakahola cult deaths.",
    "Karachi collapse toll 11 after 3 more bodies found Sat.",
    "Pakistan troops to Saudi as Houthis hit Jeddah, gas sites.",
    "US disables Pacific Archer breaching the Iran blockade.",
    "EU budget talks collapse over budget + $49bn Ukraine loan.",
    "Zelensky curbs media on strikes; slams Trump 'friendship'.",
    "UN peacekeepers preparing to leave southern Lebanon.",
    "UN warns hunger will deepen in the Middle East.",
    "South Sudan voter registration closes; polls 11 Feb 2027.",
    "Peru helicopter crashes in VRAEM rescue mission, 8 killed.",
    "El Nino rains flood Peru + Ecuador; 34 dead in Ecuador.",
    "Canary Islands: 8 bodies found on a migrant boat.",
    "Argentina bans central bank printing money for government.",
    "Tribunal rejects bid to halt Falklands oil drilling, 18-3.",
    "India: delimitation bill changes seats of 97 MPs.",
    "Canada court largely upholds Quebec symbols ban.",
    "US draws up 'black-level' catastrophic cyber-attack plan.",
    "BepiColombo reaches Mercury after glitch (ESA).",
    "Swiss voters ease arms exports to 36 partner countries.",
    "Recruiters lured Brazilians to fight for Russia, stole pay.",
    "Senegal's young risk their lives to reach Europe.",
    "US economy grew 4.3% in Q3; Dec Fed rise ~98% priced.",
    "Two American Airlines jets clip wingtips in Washington.",
    "Uganda starts Africa's first mRNA Ebola vaccine trial.",
    "S&P cuts France's outlook to negative.",
    "US weather alerts cover 63m+ as Thanksgiving travel ends.",
    "Pakistan-Saudi-Turkiye defence talks.",
]

TIMELINE = [
    ("01:00 UTC", "FRI", "NZ count out"),
    ("09:30 PT", "SAT", "LA quake M5.0"),
    ("09:00 CET", "SUN", "Spain polls open"),
    ("EVENING", "SUN", "Italy wins Davis Cup 2-1"),
    ("21:00 UTC", "SUN", "Spain: PP+Vox majority"),
    ("ALL DAY", "SUN", "Taiwan results in"),
]

# Pin positions as fractions of the map box; nudged so no two pins touch.
# (Spain, LA, Myanmar, Taiwan, Kunar, Bologna, Geneva, Gaza, Hormuz,
#  Kuwait, Cloud One/US, Israel, Ukraine, US markets)
PINS = [
    (0.44, 0.33), (0.13, 0.42), (0.78, 0.52), (0.86, 0.44), (0.70, 0.38),
    (0.49, 0.30), (0.54, 0.24), (0.55, 0.52), (0.66, 0.50), (0.62, 0.38),
    (0.16, 0.34), (0.52, 0.42), (0.62, 0.14), (0.20, 0.38),
]

CONTINENTS = [
    [(0.02, 0.25), (0.06, 0.10), (0.14, 0.08), (0.20, 0.14), (0.19, 0.28),
     (0.14, 0.34), (0.08, 0.36), (0.03, 0.32)],  # North America
    [(0.16, 0.48), (0.21, 0.44), (0.24, 0.52), (0.22, 0.68),
     (0.19, 0.62)],  # South America
    [(0.46, 0.12), (0.52, 0.08), (0.55, 0.14), (0.52, 0.20),
     (0.47, 0.20)],  # Europe
    [(0.47, 0.34), (0.54, 0.30), (0.58, 0.38), (0.56, 0.56), (0.51, 0.58),
     (0.48, 0.46)],  # Africa
    [(0.56, 0.08), (0.70, 0.05), (0.85, 0.10), (0.90, 0.20), (0.84, 0.30),
     (0.72, 0.32), (0.62, 0.26), (0.57, 0.16)],  # Asia
    [(0.80, 0.62), (0.88, 0.60), (0.90, 0.68), (0.83, 0.70)],  # Australia
]

FOOTER = [
    ("DATE RULE: this page sums up SUNDAY 29 NOVEMBER 2026 \u2014 Sunday's "
     "events plus Saturday's events first reported in Sunday's editions.",
     CREAM),
    ("Overnight stories are dated honestly in the timeline.", CREAM),
    ("Results as of 23:00 UTC Sun 29 Nov. Spain seats provisional (98% "
     "counted). NOT ON THIS PAGE: Macy's parade do-over (28 Nov) \u2022 "
     "Kuwait drone strike (26 Nov event).", (210, 205, 190)),
    ("Myanmar tolls: REPORTED, unverified. \u2022 ONE DAY ON EARTH \u2022 "
     "45 stories, 12 regions.", GOLD),
]


def draw_masthead(d):
    d.rectangle([0, 0, W, 72], fill=BLACK)
    d.text((W // 2, 8), "ONE DAY ON EARTH", font=serif_b(34), fill=CREAM,
           anchor="ma")
    d.text((W // 2, 48),
           "SUNDAY 29 NOVEMBER 2026  \u2022  45 STORIES  \u2022  12 REGIONS"
           "  \u2022  ALL TIMES UTC",
           font=sans_b(12), fill=GOLD, anchor="ma")
    d.rectangle([0, 70, W, 72], fill=GOLD)


def draw_lead(d, idx, x, y):
    num, kicker, head, b1, b2, src, tag = LEADS[idx]
    w, h = 512, 214
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=PAPER, outline=LINE)
    ix, iw = x + 12, w - 24
    d.ellipse([ix, y + 8, ix + 22, y + 30], fill=RED)
    d.text((ix + 11, y + 11), str(num), font=sans_b(12), fill=(255, 255, 255),
           anchor="ma")
    d.text((ix + 28, y + 11), kicker, font=sans_b(12), fill=RED)
    tf = sans_b(9)
    tw = int(tf.getlength(tag)) + 12
    d.rounded_rectangle([x + w - 12 - tw, y + 9, x + w - 12, y + 25], radius=8,
                        fill=BLACK)
    d.text((x + w - 12 - tw + 6, y + 12), tag, font=tf, fill=GOLD)
    sy = y + 36
    SCENES[idx](d, ix, sy, iw, 64)
    d.text((ix, sy + 70), head, font=sans_b(21), fill=INK)
    bf = sans(12)
    lines = wrap(b1, bf, iw, 2) + wrap(b2, bf, iw, 2)
    yy = sy + 96
    for ln in lines[:4]:
        d.text((ix, yy), ln, font=bf, fill=(40, 40, 40))
        yy += 15
    d.text((ix, y + h - 16), src, font=sans(10), fill=GREY)


def draw_numbers(d):
    d.rectangle([0, 500, W, 548], fill=BLACK)
    cw = W // 8
    for i, (num, label) in enumerate(NUMBERS):
        cx = i * cw + cw // 2
        d.text((cx, 506), num, font=sans_b(20), fill=GOLD, anchor="ma")
        lf = sans(9)
        yy = 529
        for ln in wrap(label, lf, cw - 10, 2):
            d.text((cx, yy), ln, font=lf, fill=CREAM, anchor="ma")
            yy += 11
    d.rectangle([0, 548, W, 550], fill=GOLD)


def draw_pictured(d):
    xs = [0, 205, 410, 615, 820]
    ws = [205, 205, 205, 205, 204]
    ys = [552, 644]
    for row in range(2):
        for col in range(5):
            item = PICTURED[row * 5 + col]
            num, region, head, body, src = item
            x, y, cw = xs[col], ys[row], ws[col]
            d.rectangle([x, y, x + cw - 1, y + 91], fill=PAPER, outline=LINE)
            icon(d, num, x + 8, y + 6)
            rl = "%d \u2022 %s \u2014 %s" % (num, region, src)
            fit_text(d, rl, sans_b(10), cw - 58, x + 52, y + 8, RED)
            hf = fit_font(_SANS_B, head, cw - 16, 12, 10)
            d.text((x + 8, y + 48), head, font=hf, fill=INK)
            bf = sans(10)
            yy = y + 64
            for ln in wrap(body, bf, cw - 16, 2):
                d.text((x + 8, yy), ln, font=bf, fill=(40, 40, 40))
                yy += 12


def draw_list(d):
    d.rectangle([0, 736, W, 738], fill=GOLD)
    xs = [6, 348, 690]
    cols = [LIST_ITEMS[0:11], LIST_ITEMS[11:21], LIST_ITEMS[21:31]]
    for ci, col in enumerate(cols):
        x = xs[ci]
        for ri, text in enumerate(col):
            num = 15 + ci * 11 + ri if ci < 2 else 15 + 21 + ri
            line = "%d. %s" % (num, text)
            fnt = fit_font(_SANS, line, 330, 10, 9)
            fit_text(d, line, fnt, 330, x, 744 + ri * 12, INK)


def draw_map_timeline(d):
    d.text((12, 880), "WORLD MAP \u2014 PINS 1\u201314", font=sans_b(10),
           fill=GREY)
    d.text((580, 880), "TIMELINE (UTC)", font=sans_b(10), fill=GREY)
    d.line([568, 880, 568, 962], fill=LINE, width=1)
    mx, my, mw, mh = 12, 894, 544, 66
    d.rectangle([mx, my, mx + mw, my + mh], fill=(233, 238, 234),
                outline=LINE)
    for poly in CONTINENTS:
        pts = [(mx + fx * mw, my + fy * mh) for fx, fy in poly]
        d.polygon(pts, fill=(198, 203, 192), outline=(150, 155, 145))
    pf = sans_b(9)
    for i, (fx, fy) in enumerate(PINS, start=1):
        px, py = mx + fx * mw, my + fy * mh
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py), str(i), font=pf, fill=(255, 255, 255), anchor="mm")
    tf = sans_b(10)
    ef = sans(10)
    for i, (when, day, event) in enumerate(TIMELINE):
        yy = 892 + i * 12
        d.text((580, yy), when, font=tf, fill=INK)
        d.text((652, yy), day, font=tf, fill=RED)
        d.text((688, yy), event, font=ef, fill=(40, 40, 40))


def draw_footer(d):
    d.rectangle([0, 964, W, H], fill=BLACK)
    ff = sans(10)
    yy = 970
    for text, colour in FOOTER:
        d.text((12, yy), text, font=ff, fill=colour)
        yy += 12


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    for i in range(4):
        draw_lead(d, i, (i % 2) * 512, 72 + (i // 2) * 214)
    draw_numbers(d)
    draw_pictured(d)
    draw_list(d)
    draw_map_timeline(d)
    draw_footer(d)
    # Seeded paper grain: deterministic texture + file size.
    rng = random.Random(SEED)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for _ in range(GRAIN_POINTS):
        gx = rng.randrange(W)
        gy = rng.randrange(H)
        shade = rng.choice([(0, 0, 0, 14), (255, 255, 255, 12), (0, 0, 0, 22)])
        od.point((gx, gy), fill=shade)
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    return img


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    if PIL_OK:
        img = build()
        img.save(out_path, format="PNG", compress_level=6)
    else:
        bundled = Path(__file__).resolve().parent / "entry.png"
        shutil.copyfile(bundled, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


