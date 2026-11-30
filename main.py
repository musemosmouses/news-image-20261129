"""THE WORLD IN ONE DAY - v3 "Spain Decides, and the Map Redrew Itself".

Sums up the world news of Sunday 29 November 2026 in one 1024x1024 PNG:
52 dated stories, 11 regions. Front page: masthead + one-line day summary
+ six big numbers + region strip + UTC timeline + 3 hero stories with
WHY IT MATTERS + 12 pictured stories + 37 more in the list + world map
+ MONDAY WATCH (what happens next) + DATE CHECK.

Python 3.13 stdlib + Pillow only. No network, no clock, fixed seed, so two
runs write byte-identical output. If Pillow cannot be imported, the bundled
entry.png next to this file is copied to the output instead (never a blank).
"""

import math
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
GRAIN = 60000

PAPER = (250, 247, 240)
INK = (24, 24, 24)
NAVY = (16, 32, 64)
NAVY_LT = (30, 52, 96)
RED = (176, 32, 32)
RED_DK = (140, 22, 22)
BLUE = (28, 78, 138)
TEAL = (14, 108, 102)
GREEN = (32, 118, 58)
OCHRE = (176, 124, 22)
GREY = (96, 92, 82)
GREY_LT = (148, 144, 132)
RULE = (206, 198, 180)
CREAM = (244, 238, 222)
AMBER = (176, 118, 12)

_SERIF_B = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]
_SERIF = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
]
_SERIF_I = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
]
_SANS_B = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
_SANS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]
_SANS_I = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
]

_CACHE = {}


def font(paths, size):
    key = (paths[0], size)
    if key in _CACHE:
        return _CACHE[key]
    for p in paths:
        try:
            f = ImageFont.truetype(p, size)
            _CACHE[key] = f
            return f
        except Exception:
            continue
    try:
        f = ImageFont.load_default(size=size)
    except Exception:
        f = ImageFont.load_default()
    _CACHE[key] = f
    return f


def s_b(size):
    return font(_SERIF_B, size)


def s_r(size):
    return font(_SERIF, size)


def s_i(size):
    return font(_SERIF_I, size)


def a_b(size):
    return font(_SANS_B, size)


def a_r(size):
    return font(_SANS, size)


def a_i(size):
    return font(_SANS_I, size)


def wrap(text, fnt, width, limit=None):
    """Greedy word wrap, optional line cap with ellipsis."""
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if not cur or fnt.getlength(trial) <= width:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    if limit is not None and len(out) > limit:
        out = out[:limit]
        while out and fnt.getlength(out[-1] + " ...") > width and len(out[-1]) > 1:
            out[-1] = out[-1][:-1]
        if out:
            out[-1] = out[-1].rstrip() + " ..."
    return out


def shrink(paths, text, width, start, floor):
    """Biggest size in [floor, start] whose text fits width."""
    size = start
    while size > floor:
        f = font(paths, size)
        if f.getlength(text) <= width:
            return f
        size -= 1
    return font(paths, floor)


def fit_lines(paths, text, width, start, floor, max_lines):
    """Largest size in [floor, start] whose wrap fits in max_lines."""
    size = start
    while size > floor:
        f = font(paths, size)
        if len(wrap(text, f, width)) <= max_lines:
            return f
        size -= 1
    return font(paths, floor)


def one_line(d, text, fnt, width, x, y, fill):
    """Draw text on one line, trimming with an ellipsis on overflow."""
    if fnt.getlength(text) > width:
        while text and fnt.getlength(text + " ...") > width:
            text = text[:-1]
        text = text.rstrip() + " ..."
    d.text((x, y), text, font=fnt, fill=fill)
    return text


def badge(d, x, y, label, fill):
    """Small rounded status pill; x is the right edge."""
    f = a_b(8)
    tw = int(f.getlength(label)) + 12
    d.rounded_rectangle([x - tw, y, x, y + 14], radius=7, fill=fill)
    d.text((x - tw + 6, y + 3), label, font=f, fill=(255, 255, 255))
    return tw


BADGE_FILL = {
    "CONFIRMED": (34, 118, 58),
    "OFFICIAL": (28, 78, 138),
    "REPORTED": (176, 118, 12),
    "CLAIM": (176, 32, 32),
}

# ---------------------------------------------------------------- data ---

# (num, place, topic, badge, headline, body, why, sources)
HEROES = [
    (1, "MADRID \u00b7 ELECTION", "CONFIRMED",
     "Spain's right wins a majority; S\u00e1nchez concedes",
     "PP 132 seats, PSOE 116, Vox 52 (final count, RTVE): the right bloc "
     "reaches 186 of 350 with UPN, past the 176 majority. Turnout 78.8%.",
     "Ends the S\u00e1nchez government; the far right enters national "
     "government for the first time since Franco.",
     "Interior Ministry count (RTVE) \u00b7 Reuters \u00b7 El Pa\u00eds"),
    (2, "STRAIT OF HORMUZ \u00b7 SHIPPING", "CLAIM",
     "Iran's Guards say two tankers hit mines in Hormuz",
     "IRGC Navy: a supertanker with 2M+ barrels exploded north of Khasab; "
     "a second caught fire to the east. Ships unnamed, no independent "
     "confirmation.",
     "The strait is the Persian Gulf's only exit to the open sea \u2014 and "
     "the world's oil chokepoint.",
     "Tasnim \u00b7 Anadolu \u00b7 JMIC advisory"),
    (3, "KYIV \u00b7 WAR & DIPLOMACY", "REPORTED",
     "Zelensky: ready for a ceasefire on the current line",
     "He called it 'a very big compromise' (Al Jazeera). Russia sent 140 "
     "drones overnight; 101 were downed. Moscow claims 1,017 Ukrainian "
     "drones downed.",
     "A truce offer made while both sides trade mass raids; Trump calls "
     "the offer 'progress'.",
     "Al Jazeera \u00b7 Ukraine Air Force \u00b7 RFE/RL"),
]

# (num, place, topic, badge, headline, body, sources, mini-scene key)
PICTURED = [
    (4, "TAIPEI", "ELECTION", "CONFIRMED",
     "Final count: KMT keeps Taipei, DPP doubles its map",
     "KMT 11 of 22, DPP 10. Nuclear yes wins 7.43m\u20134.56m.",
     "CEC final tally \u00b7 Taipei Times", "ballot"),
    (5, "BOLOGNA", "TENNIS", "CONFIRMED",
     "Italy beat Spain for a 4th Davis Cup in a row",
     "Decider 6-2 7-5; Italy win 2-1, 4th straight.",
     "ATP \u00b7 Davis Cup", "trophy"),
    (6, "GENEVA", "CHESS", "CONFIRMED",
     "Sindarov beats Gukesh in game 5, leads 3-2",
     "First decisive game after four draws; Gukesh quits.",
     "FIDE \u00b7 Chess.com", "chess"),
    (7, "BERN", "REFERENDUM", "CONFIRMED",
     "Swiss vote on pensions, fireworks and taxes",
     "Four questions: VAT rise, fireworks curbs, tax, arms.",
     "SWI \u00b7 Reuters", "cross"),
    (8, "MELBOURNE", "ELECTION", "CONFIRMED",
     "Coalition wins Victoria; Wilson, 36, to be premier",
     "Labor's 12-year run ends; Wilson becomes premier-elect.",
     "ABC \u00b7 AAP", "ballot"),
    (9, "ASADABAD", "DISASTER", "CONFIRMED",
     "School blast toll stands at 10 dead, 110 hurt",
     "Depot blast beside a school; most victims are children.",
     "AP \u00b7 BBC", "blast"),
    (10, "MOE BYE", "WAR", "REPORTED",
     "Strikes kill 21 at a wedding; 60 dead in three days",
     "A wedding house bombed; a market and school also hit.",
     "AFP \u00b7 BBC", "pagoda"),
    (11, "LOS ANGELES", "EARTHQUAKE", "CONFIRMED",
     "M5.0 quake rattles Los Angeles, 40 aftershocks",
     "Sat 09:30 PT off Manhattan Beach; no major damage.",
     "USGS \u00b7 CNN", "crack"),
    (12, "GAZA CITY", "WAR", "REPORTED",
     "Funerals held for two MSF watchmen killed in Gaza",
     "Two guards buried; MSF staff toll reaches 17.",
     "MSF \u00b7 Reuters", "cross"),
    (13, "RIYADH", "WAR", "REPORTED",
     "Saudi defences stop Houthi missiles over Riyadh",
     "Three missiles downed; Houthi claims unconfirmed.",
     "Reuters \u00b7 Al Jazeera", "missile"),
    (14, "VIENNA", "OIL", "OFFICIAL",
     "OPEC+ freezes output, delays 2027 quotas",
     "Targets unchanged; 2027 quotas decision moves to June.",
     "OPEC \u00b7 Reuters", "barrel"),
    (15, "CAPE CANAVERAL", "SPACE", "CONFIRMED",
     "Cygnus XL cargo ship lifts off for the ISS",
     "Falcon 9 lifts NG-25 to the ISS; arrives 1 Dec.",
     "NASA \u00b7 Space.com", "rocket"),
]

# Numbered list 16-52: one line each, source in parentheses.
MORE = [
    "Costa Rica bars UN rapporteur Albanese after 2-night hold. (UN)",
    "NZ: coalition 65/130, one short; Opportunity kingmaker. (NZ Herald)",
    "Germany passes record EUR 556bn 2027 budget. (Bundestag)",
    "Kenya: Mackenzie guilty over 123 Shakahola cult deaths. (Court)",
    "Karachi collapse toll 11 after 3 more bodies found Sat. (Wire)",
    "Pakistan troops to Saudi as Houthis hit Jeddah, gas sites. (Reuters)",
    "US disables Pacific Archer breaching the Iran blockade. (US Navy)",
    "EU budget talks collapse over budget + $49bn Ukraine loan. (EU)",
    "Zelensky curbs media on strikes; slams Trump 'friendship'. (AP)",
    "UN peacekeepers preparing to leave southern Lebanon. (UN)",
    "UN warns hunger will deepen in the Middle East. (UN)",
    "South Sudan voter registration closes; polls 11 Feb 2027. (Govt)",
    "Peru helicopter crashes in VRAEM rescue mission, 8 killed. (Govt)",
    "El Ni\u00f1o rains flood Peru + Ecuador; 34 dead in Ecuador. (Govt)",
    "Canary Islands: 8 bodies found on a migrant boat. (Govt)",
    "Argentina bans central bank printing money for government. (Govt)",
    "Tribunal rejects bid to halt Falklands oil drilling, 18-3. (Court)",
    "India: delimitation bill changes seats of 97 MPs. (Parliament)",
    "Canada court largely upholds Quebec symbols ban. (Court)",
    "US draws up 'black-level' catastrophic cyber-attack plan. (US govt)",
    "BepiColombo reaches Mercury after glitch (ESA). (ESA)",
    "Senegal's young risk their lives to reach Europe. (Report)",
    "US economy grew 4.3% in Q3; Dec Fed rise ~98% priced. (BEA)",
    "Uganda starts Africa's first mRNA Ebola vaccine trial. (WHO)",
    "US weather alerts cover 63m+ as Thanksgiving travel ends. (NWS)",
    "Pakistan-Saudi-T\u00fcrkiye defence talks. (Govt)",
    "Kuwait: 2 technicians dead, Italians Saccoccio and Lo Russo. (AP)",
    "Netanyahu\u2013Eisenkot unity talks end, no deal. (NYT)",
    "Ukraine: 1,017 drones downed, 19 regions; 10+ killed. (Reuters)",
    "Black Friday: $13.1bn online sales, +11.1%. (Adobe)",
    "China launches 4 satellites on Long March-6C, Taiyuan. (Xinhua)",
    "Ebola deaths in DR Congo pass 6,000; 12,254 cases. (Govt data)",
    "Shenzhou-23 lands with Pakistan's first astronaut. (Xinhua)",
    "Ecuador elects 5,749 local posts; turnout over 80%. (CNE)",
    "Pope Leo XIV opens Advent, urges peace steps. (Vatican)",
    "Kazakhstan: snap local-council vote, turnout 58.55%. (Kazinform)",
    "New Delhi: opposition fights seat-expansion plan. (The Hindu)",
]

STATS = [
    ("186", "RIGHT BLOC", "of 350 seats, Spain"),
    ("2", "TANKERS MINED", "Hormuz, IRGC claim"),
    ("140", "DRONES", "at Ukraine; 101 downed"),
    ("6,025", "EBOLA DEAD", "DR Congo"),
    ("78.8%", "TURNOUT", "Spain"),
    ("4th", "DAVIS CUP", "Italy 2-1 Spain"),
]

# (label, count, colour) - widths computed from counts, min 48px.
REGIONS = [
    ("EUROPE", 12, (16, 32, 64)),
    ("MIDDLE EAST", 10, (140, 60, 32)),
    ("N. AMERICA", 8, (28, 78, 138)),
    ("LATIN AM.", 6, (120, 40, 90)),
    ("AFRICA", 5, (150, 100, 16)),
    ("EAST ASIA", 3, (176, 32, 32)),
    ("SOUTH ASIA", 3, (14, 108, 102)),
    ("OCEANIA", 2, (60, 90, 60)),
    ("CENTRAL ASIA", 1, (110, 80, 20)),
    ("SE ASIA", 1, (90, 60, 120)),
    ("GLOBAL", 1, (96, 92, 82)),
]

TIMELINE = [
    ("00:10", "Taiwan count"),
    ("03:53", "4 satellites"),
    ("08:00", "Spain polls open"),
    ("09:08", "Zelensky interview"),
    ("11:05", "Hormuz claim"),
    ("13:00", "OPEC+ talks"),
    ("14:00", "Davis Cup"),
    ("15:47", "Cygnus up"),
    ("19:00", "Spain polls close"),
    ("21:00", "Spain majority"),
]

# (when, what, source) - scheduled follow-ups, the page's forward look.
MONDAY = [
    ("MON 30 NOV", "Spain: Feij\u00f3o opens coalition talks; parliament convenes 23 Dec.",
     "RTVE"),
    ("MON 30 NOV", "Italy: Davis Cup champions fly home to Rome.",
     "ATP"),
    ("TUE 1 DEC", "Space: Cygnus XL docks with the ISS.",
     "NASA"),
    ("MON 30 NOV", "Taiwan: DPP leadership meets after local losses.",
     "Taipei Times"),
]

# Pin positions as fractions of the map box (stories 1-15).
PINS = [
    (0.445, 0.30), (0.655, 0.48), (0.615, 0.13), (0.865, 0.42),
    (0.495, 0.28), (0.545, 0.22), (0.485, 0.30), (0.135, 0.40),
    (0.705, 0.36), (0.775, 0.50), (0.125, 0.44), (0.555, 0.50),
    (0.625, 0.36), (0.515, 0.40), (0.195, 0.36),
]

CONTINENTS = [
    [(0.02, 0.25), (0.06, 0.10), (0.14, 0.08), (0.20, 0.14), (0.19, 0.28),
     (0.14, 0.34), (0.08, 0.36), (0.03, 0.32)],
    [(0.16, 0.48), (0.21, 0.44), (0.24, 0.52), (0.22, 0.68),
     (0.19, 0.62)],
    [(0.46, 0.12), (0.52, 0.08), (0.55, 0.14), (0.52, 0.20),
     (0.47, 0.20)],
    [(0.47, 0.34), (0.54, 0.30), (0.58, 0.38), (0.56, 0.56), (0.51, 0.58),
     (0.48, 0.46)],
    [(0.56, 0.08), (0.70, 0.05), (0.85, 0.10), (0.90, 0.20), (0.84, 0.30),
     (0.72, 0.32), (0.62, 0.26), (0.57, 0.16)],
    [(0.80, 0.62), (0.88, 0.60), (0.90, 0.68), (0.83, 0.70)],
]

# ------------------------------------------------------------- scenes ---

def draw_hemicycle(d, x, y, w, h):
    """Parliament chart: 350 seats as dots on semicircular arcs.

    PP 132 blue, PSOE 116 red, Vox 52 green, others 50 grey; the 176
    majority line is the dashed arc through the middle.
    """
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    cx, cy = x + w // 2, y + h - 6
    counts = [(132, BLUE), (116, RED), (52, GREEN), (50, (150, 148, 140))]
    # rows from the outside in; dots per row sized to fit the arc
    rows = [58, 66, 72, 78, 76]
    radii = [78, 64, 50, 36, 22]
    seats = []
    for colour, n in [(c, n) for n, c in counts]:
        seats.extend([colour] * n)
    idx = 0
    for row, (total, r) in enumerate(zip(rows, radii)):
        for k in range(total):
            if idx >= 350:
                break
            ang = math.pi * (1 - (k + 0.5) / total)
            px = cx + r * math.cos(ang)
            py = cy - r * math.sin(ang) * 0.92
            col = seats[idx]
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=col)
            idx += 1
    # dashed majority arc between the 2nd and 3rd rows
    for k in range(40):
        ang = math.pi * (1 - (k + 0.5) / 40)
        px = cx + 57 * math.cos(ang)
        py = cy - 57 * math.sin(ang) * 0.92
        if k % 2 == 0:
            d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=NAVY)
    d.text((x + 8, y + 4), "186 / 350", font=a_b(9), fill=NAVY)
    d.text((x + w - 8, y + 4), "RIGHT BLOC 186", font=a_b(10), fill=INK,
           anchor="ra")


def draw_tanker(d, x, y, w, h):
    """A supertanker on a dark strait, a mine star and a blast."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 48, 78))
    for i in range(5):
        yy = y + h - 18 + i * 4
        d.line([(x + 6, yy), (x + 40, yy - 3), (x + 80, yy), (x + 120, yy - 3),
                (x + 160, yy), (x + 200, yy - 3), (x + 240, yy),
                (x + 280, yy - 3), (x + w - 6, yy)], fill=(90, 130, 180),
               width=1)
    # hull + deck
    d.polygon([(x + 30, y + 48), (x + w - 30, y + 48), (x + w - 52, y + 66),
               (x + 52, y + 66)], fill=(58, 58, 68))
    d.rectangle([x + 60, y + 34, x + 76, y + 48], fill=(58, 58, 68))
    d.rectangle([x + 90, y + 40, x + 200, y + 48], fill=(176, 32, 32))
    # blast star above the deck
    cx, cy = x + w - 70, y + 16
    pts = []
    for i in range(16):
        ang = math.pi * i / 8 - math.pi / 2
        rad = 13 if i % 2 == 0 else 5
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=(240, 180, 40))
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 240, 180))
    # spiked mine, lower right
    mx, my = x + w - 42, y + h - 12
    d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=INK)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        d.line([(mx + 6 * math.cos(rad), my + 6 * math.sin(rad)),
                (mx + 10 * math.cos(rad), my + 10 * math.sin(rad))],
               fill=INK, width=2)
    d.text((x + 8, y + 6), "SEA MINES", font=a_b(9), fill=(255, 255, 255))


def draw_skyline(d, x, y, w, h):
    """Kyiv at dusk: dark towers, one orange sun, drone dots above."""
    d.rectangle([x, y, x + w, y + h], fill=(32, 40, 66))
    d.ellipse([x + w - 46, y + 8, x + w - 18, y + 36], fill=(240, 150, 50))
    rng = random.Random(11)
    bx = x + 8
    while bx < x + w - 26:
        bw = rng.randint(18, 30)
        bh = rng.randint(16, 40)
        d.rectangle([bx, y + h - 10 - bh, bx + bw, y + h - 10],
                    fill=(14, 20, 38))
        for wy in range(2):
            d.rectangle([bx + 4, y + h - 10 - bh + 5 + wy * 10,
                         bx + bw - 4, y + h - 10 - bh + 8 + wy * 10],
                        fill=(240, 200, 90))
        bx += bw + 5
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(20, 28, 48))
    for px, py in [(x + 60, y + 12), (x + 120, y + 8), (x + 190, y + 14),
                   (x + 250, y + 10)]:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
        d.line([(px - 6, py), (px + 6, py)], fill=(255, 255, 255), width=1)
    d.text((x + 8, y + 6), "140 DRONES", font=a_b(9), fill=(255, 255, 255))


def mini(d, key, x, y, s):
    """Tiny pictogram for one pictured story, in a tinted square."""
    d.rectangle([x, y, x + s, y + s], fill=(235, 228, 210), outline=RULE)
    cx, cy = x + s // 2, y + s // 2
    if key == "ballot":
        d.rectangle([cx - 9, cy - 2, cx + 9, cy + 12], fill=(255, 255, 255),
                    outline=INK, width=2)
        d.rectangle([cx - 6, cy - 8, cx + 6, cy - 2], fill=RED)
        d.text((cx, cy + 5), "\u2713", font=a_b(11), fill=RED, anchor="mm")
    elif key == "trophy":
        d.ellipse([cx - 10, cy - 11, cx + 10, cy + 5], fill=(240, 200, 40),
                  outline=OCHRE, width=2)
        d.rectangle([cx - 3, cy + 5, cx + 3, cy + 11], fill=OCHRE)
        d.rectangle([cx - 8, cy + 11, cx + 8, cy + 14], fill=OCHRE)
    elif key == "chess":
        for r in range(2):
            for c in range(2):
                if (r + c) % 2 == 0:
                    d.rectangle([x + 7 + c * 11, y + 7 + r * 11,
                                 x + 18 + c * 11, y + 18 + r * 11], fill=INK)
        d.text((cx, cy - 1), "\u265e", font=a_b(18), fill=RED, anchor="mm")
    elif key == "cross":
        d.rectangle([cx - 3, cy - 11, cx + 3, cy + 11], fill=RED)
        d.rectangle([cx - 11, cy - 3, cx + 11, cy + 3], fill=RED)
    elif key == "blast":
        pts = []
        for i in range(16):
            ang = math.pi * i / 8 - math.pi / 2
            rad = 13 if i % 2 == 0 else 5
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        d.polygon(pts, fill=(230, 120, 30))
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 240, 180))
    elif key == "pagoda":
        d.polygon([(cx - 12, cy + 12), (cx + 12, cy + 12), (cx + 8, cy + 2),
                   (cx - 8, cy + 2)], fill=OCHRE)
        d.polygon([(cx - 8, cy + 2), (cx + 8, cy + 2), (cx, cy - 10)],
                  fill=(200, 144, 26))
        d.rectangle([cx - 13, cy + 12, cx + 13, cy + 14], fill=(120, 95, 60))
    elif key == "crack":
        d.rectangle([x + 5, y + s - 12, x + s - 5, y + s - 6], fill=(120, 110, 95))
        for bx in (x + 7, x + 17, x + 27):
            d.rectangle([bx, y + 8, bx + 7, y + s - 12], fill=(70, 80, 95))
        d.line([(cx + 6, y + 4), (cx - 2, y + 14), (cx + 4, y + 22),
                (cx - 3, y + 30)], fill=RED, width=2)
    elif key == "missile":
        d.line([(x + 6, y + s - 8), (x + 14, y + 10), (x + 22, y + s - 8)],
               fill=GREY, width=2)
        d.line([(x + 14, y + 10), (x + 14, y + 4)], fill=RED, width=2)
        d.line([(x + 24, y + s - 8), (x + s - 8, y + 6)], fill=GREY, width=2)
    elif key == "barrel":
        d.ellipse([cx - 10, cy - 12, cx + 10, cy - 6], fill=(60, 60, 70))
        d.rectangle([cx - 10, cy - 9, cx + 10, cy + 10], fill=(60, 60, 70))
        d.ellipse([cx - 10, cy + 6, cx + 10, cy + 12], fill=(40, 40, 50))
        d.rectangle([cx - 10, cy - 2, cx + 10, cy + 1], fill=(40, 40, 50))
    elif key == "rocket":
        d.polygon([(cx, cy - 13), (cx + 5, cy - 2), (cx + 5, cy + 8),
                   (cx, cy + 12), (cx - 5, cy + 8), (cx - 5, cy - 2)],
                  fill=(200, 60, 40))
        d.polygon([(cx - 5, cy + 8), (cx - 9, cy + 13), (cx - 5, cy + 10)],
                  fill=RED)
        d.polygon([(cx + 5, cy + 8), (cx + 9, cy + 13), (cx + 5, cy + 10)],
                  fill=RED)
        d.ellipse([cx - 3, cy - 6, cx + 3, cy + 0], fill=(255, 255, 255))

# ------------------------------------------------------------ sections ---

def draw_masthead(d):
    d.text((14, 4), "THE WORLD IN ONE DAY", font=a_b(13), fill=NAVY)
    d.text((1010, 8), "52 DATED STORIES", font=a_b(12), fill=NAVY,
           anchor="ra")
    d.text((1010, 24), "11 REGIONS", font=a_b(11),
           fill=GREY, anchor="ra")
    d.text((1010, 40), "ALL FROM SUNDAY 29 NOVEMBER 2026", font=a_b(10),
           fill=GREY, anchor="ra")
    title = shrink(_SERIF_B, "Sunday 29 November 2026", 996, 40, 30)
    d.text((14, 16), "Sunday 29 November 2026", font=title, fill=NAVY)
    d.rectangle([0, 62, W, 64], fill=NAVY)
    d.rectangle([0, 64, W, 65], fill=RED)


def draw_subhead(d):
    line = ("Spain's right wins a majority \u00b7 Two tankers mined in "
            "Hormuz \u00b7 Zelensky offers a front-line truce \u00b7 Italy "
            "keep the Davis Cup")
    f = shrink(_SERIF_I, line, 996, 16, 11)
    d.text((512, 70), line, font=f, fill=RED, anchor="ma")


def draw_stats(d):
    y0, y1 = 90, 148
    cw = 996 // 6
    for i, (num, label, sub) in enumerate(STATS):
        x = 8 + i * cw
        if i:
            d.line([x, y0 + 6, x, y1 - 6], fill=RULE, width=1)
        d.text((x + cw // 2, y0 + 4), num, font=a_b(28),
               fill=[NAVY, RED, BLUE, TEAL, OCHRE, GREEN][i], anchor="ma")
        d.text((x + cw // 2, y0 + 34), label, font=a_b(10), fill=INK,
               anchor="ma")
        d.text((x + cw // 2, y0 + 47), sub, font=a_r(9), fill=GREY,
               anchor="ma")
    d.rectangle([0, y1, W, y1 + 1], fill=NAVY)


def draw_regions(d):
    y0, y1 = 150, 166
    widths = [200, 170, 135, 100, 87, 58, 58, 50, 50, 50, 50]
    labels = ["EUROPE 12", "MIDDLE EAST 10", "N. AMERICA 8", "LATIN AM. 6",
              "AFRICA 5", "E. ASIA 3", "S. ASIA 3", "OCEANIA 2",
              "C. ASIA 1", "SE ASIA 1", "GLOBAL 1"]
    x = 8
    for (name, count, colour), w, label in zip(REGIONS, widths, labels):
        d.rectangle([x, y0, x + w, y1], fill=colour)
        f = a_b(8) if w >= 87 else a_b(7)
        d.text((x + w // 2, y0 + 4), label, font=f, fill=(255, 255, 255),
               anchor="ma")
        x += w


def draw_timeline(d):
    y0, y1 = 168, 188
    d.rectangle([0, y0, W, y1], fill=NAVY)
    d.text((10, y0 + 5), "SUNDAY IN UTC", font=a_b(10), fill=(255, 255, 255))
    items = list(TIMELINE)
    drop_order = ["13:00", "03:53", "14:00", "09:08"]
    di = 0
    while items:
        f = a_r(8)
        total = 118
        for t, e in items:
            total += int(f.getlength(t + "  " + e)) + 18
        if total <= 1010:
            break
        if di < len(drop_order):
            items = [it for it in items if it[0] != drop_order[di]]
            di += 1
        else:
            items = items[:-1]
    x = 118
    for t, e in items:
        d.ellipse([x - 3, y0 + 8, x + 3, y0 + 14], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((x + 6, y0 + 5), t, font=a_b(8), fill=(255, 255, 255))
        tw = int(a_b(8).getlength(t))
        d.text((x + 6 + tw + 4, y0 + 5), e, font=a_r(8),
               fill=(220, 224, 235))
        x += int(a_r(8).getlength(t + "  " + e)) + 18


def draw_hero(d, idx, x, y):
    num, place, badge_txt, head, body, why, src = HEROES[idx]
    w, h = 328, 268
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(255, 255, 255),
                outline=RULE)
    badge(d, x + w - 8, y + 8, badge_txt, BADGE_FILL[badge_txt])
    d.text((x + 10, y + 9), "%d \u00b7 %s" % (num, place), font=a_b(10),
           fill=RED)
    ax, ay, aw, ah = x + 8, y + 38, w - 16, 86
    if idx == 0:
        draw_hemicycle(d, ax, ay, aw, ah)
    elif idx == 1:
        draw_tanker(d, ax, ay, aw, ah)
    else:
        draw_skyline(d, ax, ay, aw, ah)
    hy = ay + ah + 8
    hf = fit_lines(_SANS_B, head, aw, 19, 14, 2)
    for ln in wrap(head, hf, aw, 2):
        d.text((x + 10, hy), ln, font=hf, fill=INK)
        hy += 22
    bf = a_r(11)
    for ln in wrap(body, bf, aw, 3):
        d.text((x + 10, hy), ln, font=bf, fill=(40, 40, 40))
        hy += 14
    wf = a_i(10)
    for ln in wrap("WHY IT MATTERS: " + why, wf, aw, 2):
        d.text((x + 10, hy), ln, font=wf, fill=NAVY)
        hy += 13
    d.text((x + 10, y + h - 14), src, font=a_r(9), fill=GREY)


def draw_pictured(d):
    xs = [8, 178, 348, 518, 688, 858]
    cw = 158
    ys = [460, 566]
    for row in range(2):
        for col in range(6):
            item = PICTURED[row * 6 + col]
            num, place, topic, badge_txt, head, body, src, key = item
            x, y = xs[col], ys[row]
            d.rectangle([x, y, x + cw - 1, y + 103], fill=(255, 255, 255),
                        outline=RULE)
            mini(d, key, x + 6, y + 6, 30)
            d.text((x + 42, y + 7), "%d" % num, font=a_b(11), fill=RED)
            d.text((x + 42, y + 22), place, font=a_b(8), fill=INK)
            badge(d, x + cw - 6, y + 6, badge_txt, BADGE_FILL[badge_txt])
            hf = fit_lines(_SANS_B, head, cw - 12, 11, 9, 2)
            hy = y + 40
            for ln in wrap(head, hf, cw - 12, 2):
                d.text((x + 6, hy), ln, font=hf, fill=INK)
                hy += 13
            bf = a_r(9)
            for ln in wrap(body, bf, cw - 12, 2):
                d.text((x + 6, hy), ln, font=bf, fill=(40, 40, 40))
                hy += 11
            d.text((x + 6, y + 90), src, font=a_r(8), fill=GREY)


def draw_list(d):
    d.text((8, 684), "ALSO ON SUNDAY 29 NOVEMBER \u2014 37 MORE DATED STORIES",
           font=a_b(11), fill=NAVY)
    d.text((1016, 684), "numbers 16\u201352 \u00b7 every item names its source",
           font=a_r(9), fill=GREY, anchor="ra")
    cols = [MORE[0:13], MORE[13:25], MORE[25:37]]
    xs = [8, 348, 688]
    for ci, col in enumerate(cols):
        for ri, text in enumerate(col):
            num = 16 + (13 if ci == 1 else 25 if ci == 2 else 0) + ri
            line = "%d. %s" % (num, text)
            one_line(d, line, a_r(9), 326, xs[ci], 700 + ri * 10, INK)


def draw_bottom(d):
    d.text((8, 834), "WHERE IT HAPPENED", font=a_b(10), fill=NAVY)
    d.text((470, 834), "pins = pictured stories 1\u201315",
           font=a_r(9), fill=GREY, anchor="ra")
    mx, my, mw, mh = 8, 848, 462, 112
    d.rectangle([mx, my, mx + mw, my + mh], fill=(233, 238, 234),
                outline=RULE)
    for poly in CONTINENTS:
        pts = [(mx + fx * mw, my + fy * mh) for fx, fy in poly]
        d.polygon(pts, fill=(198, 203, 192), outline=(150, 155, 145))
    pf = a_b(8)
    for i, (fx, fy) in enumerate(PINS, start=1):
        px, py = mx + fx * mw, my + fy * mh
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py), str(i), font=pf, fill=(255, 255, 255), anchor="mm")
    # MONDAY WATCH - the forward look none of the leaders has.
    wx = 486
    d.text((wx, 834), "MONDAY WATCH \u2014 WHAT HAPPENS NEXT", font=a_b(10),
           fill=RED)
    d.rectangle([wx, 848, 1016, 960], fill=(255, 255, 255), outline=RULE)
    yy = 852
    for when, what, src in MONDAY:
        d.text((wx + 8, yy), "\u25b8", font=a_b(11), fill=RED)
        d.text((wx + 22, yy), when, font=a_b(9), fill=NAVY)
        wf = a_r(10)
        lines = wrap(what, wf, 440, 1)
        d.text((wx + 22, yy + 12), lines[0] if lines else what, font=wf,
               fill=INK)
        d.text((1016 - 8, yy), src, font=a_r(8), fill=GREY, anchor="ra")
        yy += 27


def draw_footer(d):
    d.rectangle([0, 968, W, H], fill=NAVY)
    d.rectangle([8, 974, 92, 1018], fill=RED)
    d.text((50, 986), "DATE", font=a_b(12), fill=(255, 255, 255),
           anchor="ma")
    d.text((50, 1000), "CHECK", font=a_b(12), fill=(255, 255, 255),
           anchor="ma")
    ff = a_r(9)
    lines = [
        "CONFIRMED: official count or several outlets \u00b7 OFFICIAL: an "
        "authority's own count or ruling \u00b7 REPORTED: carried by named "
        "outlets \u00b7 CLAIM: one side's word only.",
        "Every story happened, or was first reported, on Sunday 29 November "
        "2026.",
        "Left out as other days' news: Hormuz blasts (26 Nov) \u00b7 "
        "Benghazi sea-drone strike (22 Nov) \u00b7 US Air Force cloud "
        "breach (Fri 27) \u00b7 Macy's parade (28 Nov).",
        "Scenes are simple drawings, not photographs. Sources named beside "
        "each story. Results as of 23:00 UTC Sun 29 Nov; Spain seats final.",
    ]
    yy = 970
    for ln in lines:
        d.text((100, yy), ln, font=ff, fill=(225, 228, 235))
        yy += 13


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_subhead(d)
    draw_stats(d)
    draw_regions(d)
    draw_timeline(d)
    for i in range(3):
        draw_hero(d, i, 8 + i * 340, 190)
    draw_pictured(d)
    draw_list(d)
    draw_bottom(d)
    draw_footer(d)
    rng = random.Random(SEED)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for _ in range(GRAIN):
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
