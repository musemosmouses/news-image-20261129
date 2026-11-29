"""ONE DAY ON EARTH - Sunday 29 November 2026 front page.

Draws a 1024x1024 PNG front page (stdlib + PIL only, no network,
no clock, fixed seed 20261129). Falls back to copying the bundled
entry.png when PIL is not importable.
"""
import os
import random
import shutil
import sys

SEED = 20261129
W, H = 1024, 1024

# Palette: black + saffron/gold rules + cream paper + ink.
BLACK = (17, 17, 17)
GOLD = (200, 144, 26)
GOLD_DK = (160, 110, 12)
CREAM = (246, 240, 225)
PAPER = (250, 246, 235)
INK = (26, 26, 26)
GREY = (90, 86, 76)
RULE = (200, 144, 26)
RED = (178, 34, 34)
BLUE = (30, 80, 140)
TEAL = (14, 110, 105)

_FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/noto",
    "/usr/share/fonts/truetype/freefont",
    "/usr/local/share/fonts",
    "/usr/share/fonts",
]


def _find_font(names):
    for d in _FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.isfile(p):
                return p
    return None


def load_fonts():
    """Return a dict of ImageFont objects; fall back gracefully."""
    from PIL import ImageFont

    def f(names, size):
        p = _find_font(names)
        if p:
            return ImageFont.truetype(p, size)
        return ImageFont.load_default(size)

    return {
        "mast": f(["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"], 44),
        "mast_sm": f(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 13),
        "kicker": f(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 11),
        "head": f(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 17),
        "head_sm": f(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 12),
        "body": f(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 12),
        "body_sm": f(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 10),
        "tiny": f(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 9),
        "num_big": f(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 20),
        "num_lab": f(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 9),
        "list": f(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 10),
        "list_b": f(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 10),
        "foot": f(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 9),
        "foot_b": f(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 9),
    }


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, font, fill, max_w, leading=None, max_lines=None):
    """Draw wrapped text; returns y just below the last line."""
    if leading is None:
        leading = font.size + 3
    lines = wrap(draw, text, font, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def text_h(font, leading=None):
    return font.size + (3 if leading is None else leading)


# ---- drawn scenes (all PIL primitives, no images) ----

def sky(d, box, top, bot):
    d.rectangle(box, fill=top)
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        c = tuple(int(top[j] + (bot[j] - top[j]) * t) for j in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def sun(d, cx, cy, r, col=(255, 214, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=(230, 170, 40))


def mountains(d, box, col=(70, 90, 110)):
    x0, y0, x1, y1 = box
    d.polygon([(x0, y1), (x0 + 40, y0 + 18), (x0 + 90, y1)], fill=col)
    d.polygon([(x0 + 60, y1), (x0 + 130, y0 + 4), (x0 + 200, y1)],
              fill=(52, 70, 92))
    d.polygon([(x0 + 150, y1), (x0 + 205, y0 + 16), (x1, y1)], fill=col)


def waves(d, box, col=(40, 110, 160)):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 80, 130))
    for k in range(3):
        yy = y0 + 8 + k * 12
        for x in range(x0, x1, 26):
            d.arc([x, yy, x + 24, yy + 10], 180, 360, fill=col, width=2)


def ballot_box(d, box, flag_top, flag_bot):
    """Ballot box with a flag-coloured slip going in."""
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    d.rectangle([x0 + 8, y0 + 26, x1 - 8, y1 - 4], fill=(120, 70, 40),
                outline=BLACK, width=2)
    d.rectangle([x0 + 8, y0 + 26, x1 - 8, y0 + 38], fill=(90, 50, 28))
    d.rectangle([cx - 26, y0 + 30, cx + 26, y0 + 34], fill=BLACK)
    d.polygon([(cx - 20, y0 + 28), (cx + 8, y0 + 2), (cx + 24, y0 + 8),
               (cx + 2, y0 + 28)], fill=flag_top)
    d.polygon([(cx + 2, y0 + 28), (cx + 24, y0 + 8), (cx + 30, y0 + 20),
               (cx + 14, y0 + 28)], fill=flag_bot)
    d.text((cx - 8, y0 + 46), "VOTE", fill=CREAM)


def crack_lines(d, box, col=(60, 40, 20)):
    x0, y0, x1, y1 = box
    pts = [(x0 + 30, y0), (x0 + 44, y0 + 22), (x0 + 30, y0 + 44),
           (x0 + 52, y0 + 70), (x0 + 40, y1)]
    d.line(pts, fill=col, width=3)
    d.line([(x0 + 90, y0 + 6), (x0 + 78, y0 + 30), (x0 + 96, y0 + 52),
            (x0 + 84, y0 + 76)], fill=col, width=2)
    d.line([(x0 + 140, y0), (x0 + 128, y0 + 26), (x0 + 146, y0 + 50)],
           fill=col, width=2)


def building(d, x, y, w, h, col, tilt=0):
    d.rectangle([x, y, x + w, y + h], fill=col, outline=BLACK, width=1)
    for r in range(3):
        for c in range(3):
            d.rectangle([x + 5 + c * (w // 3), y + 5 + r * (h // 3),
                         x + 5 + c * (w // 3) + 7, y + 5 + r * (h // 3) + 7],
                        fill=(255, 230, 120))

WHITE = (255, 255, 255)


# ---- mini pictograms for the ten pictured stories (box ~ 190 x 46) ----

def pic_kunar(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (200, 170, 130), (150, 120, 90))
    mountains(d, (x0, y0 + 12, x1, y1 - 8))
    sun(d, x1 - 24, y0 + 12, 9, col=(255, 200, 90))
    d.polygon([(x0 + 30, y1 - 8), (x0 + 46, y0 + 26), (x0 + 62, y1 - 8)],
              fill=(230, 120, 30))


def pic_davis(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(40, 130, 70))
    d.rectangle([x0, y0 + 6, x1, y1 - 6], fill=(60, 160, 90))
    d.line([(x0, y0 + 22), (x1, y0 + 22)], fill=WHITE, width=2)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(200, 230, 60),
              outline=WHITE, width=2)
    d.arc([cx - 12, cy - 12, cx + 12, cy + 12], 300, 60, fill=WHITE, width=2)
    d.arc([cx - 12, cy - 12, cx + 12, cy + 12], 120, 240, fill=WHITE, width=2)


def pic_chess(d, box):
    x0, y0, x1, y1 = box
    sq = 11
    for r in range(4):
        for c in range(8):
            col = CREAM if (r + c) % 2 == 0 else (60, 45, 30)
            d.rectangle([x0 + c * sq, y0 + r * sq,
                         x0 + (c + 1) * sq, y0 + (r + 1) * sq], fill=col)
    d.ellipse([x0 + 90, y0 + 6, x0 + 118, y0 + 34], fill=BLACK)
    d.rectangle([x0 + 90, y0 + 34, x0 + 118, y0 + 42], fill=BLACK)
    d.ellipse([x0 + 130, y0 + 10, x0 + 154, y0 + 34], fill=WHITE,
              outline=BLACK, width=2)
    d.rectangle([x0 + 130, y0 + 34, x0 + 154, y0 + 42], fill=WHITE,
                outline=BLACK)


def pic_gaza(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (90, 90, 110), (50, 50, 70))
    d.rectangle([x0, y1 - 14, x1, y1], fill=(40, 40, 50))
    cx = (x0 + x1) // 2
    d.rectangle([cx - 4, y0 + 22, cx + 4, y1 - 14], fill=CREAM)
    d.ellipse([cx - 7, y0 + 8, cx + 7, y0 + 22], fill=(255, 190, 60))
    d.ellipse([cx - 3, y0 + 12, cx + 3, y0 + 20], fill=(255, 230, 140))
    d.text((x0 + 6, y0 + 4), "MSF", fill=WHITE)


def pic_hormuz(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (150, 190, 220), (200, 220, 240))
    waves(d, (x0, y0 + 22, x1, y1), col=(180, 220, 250))
    cx, cy = (x0 + x1) // 2, y0 + 26
    d.rectangle([cx - 60, cy - 4, cx + 60, cy + 10], fill=(140, 40, 40),
                outline=BLACK)
    d.rectangle([cx - 20, cy - 16, cx + 30, cy - 4], fill=(180, 60, 50),
                outline=BLACK)
    d.line([(cx - 40, cy - 16), (cx - 40, cy - 28)], fill=BLACK, width=2)
    d.polygon([(cx + 40, y0 + 2), (cx + 56, y0 + 14), (cx + 66, y0 + 2)],
              fill=(230, 120, 30))


def pic_kuwait(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (220, 200, 160), (190, 170, 130))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.arc([cx - 26, cy - 20, cx + 26, cy + 22], 180, 360, fill=GOLD_DK,
          width=5)
    d.rectangle([cx - 30, cy - 2, cx + 30, cy + 4], fill=GOLD_DK)
    d.rectangle([cx - 3, cy - 26, cx + 3, cy + 2], fill=GOLD_DK)
    d.text((x0 + 4, y0 + 2), "TECH", fill=INK)


def pic_cloud(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (180, 200, 230), (140, 170, 210))
    cx, cy = (x0 + x1) // 2 - 10, (y0 + y1) // 2
    d.ellipse([cx - 40, cy - 12, cx - 4, cy + 14], fill=WHITE)
    d.ellipse([cx - 18, cy - 24, cx + 22, cy + 14], fill=WHITE)
    d.ellipse([cx + 8, cy - 10, cx + 40, cy + 14], fill=WHITE)
    d.rectangle([cx + 34, cy - 6, cx + 58, cy + 16], fill=GOLD, outline=BLACK)
    d.arc([cx + 34, cy - 6, cx + 58, cy + 16], 90, 270, fill=BLACK, width=2)
    d.ellipse([cx + 42, cy - 1, cx + 50, cy + 7], fill=BLACK)


def pic_netanyahu(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (200, 200, 190), (170, 170, 160))
    for i, cx in enumerate(((x0 + x1) // 2 - 34, (x0 + x1) // 2 + 34)):
        d.ellipse([cx - 11, y0 + 6, cx + 11, y0 + 28], fill=(240, 200, 160),
                  outline=BLACK)
        d.polygon([(cx - 16, y1 - 4), (cx + 16, y1 - 4), (cx + 9, y0 + 30),
                   (cx - 9, y0 + 30)],
                  fill=[(30, 60, 110), (90, 90, 95)][i])
    d.text((x0 + 4, y0 + 2), "ROTATION?", fill=INK)


def pic_laser(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (40, 40, 70), (20, 20, 40))
    d.line([(x0 + 6, y1 - 8), (x1 - 30, y0 + 12)], fill=(255, 60, 60),
           width=3)
    d.line([(x0 + 6, y1 - 8), (x1 - 30, y0 + 12)], fill=(255, 200, 80),
           width=1)
    cx, cy = x1 - 26, y0 + 12
    d.polygon([(cx - 14, cy), (cx + 14, cy), (cx + 6, cy + 5),
               (cx - 6, cy + 5)], fill=(120, 120, 130))
    d.polygon([(cx - 20, cy - 2), (cx - 26, cy + 8), (cx - 14, cy + 4)],
              fill=(255, 120, 30))
    d.polygon([(cx + 40, y0 + 30), (cx + 52, y0 + 36), (cx + 40, y0 + 40)],
              fill=(255, 120, 30))


def pic_blackfriday(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (30, 30, 40), (60, 50, 70))
    cx, cy = (x0 + x1) // 2 - 30, (y0 + y1) // 2 + 4
    d.polygon([(cx - 24, cy - 14), (cx + 24, cy - 14), (cx + 18, cy + 18),
               (cx - 18, cy + 18)], fill=(198, 12, 48))
    d.arc([cx - 12, cy - 26, cx + 12, cy - 8], 180, 360, fill=CREAM, width=3)
    d.text((cx - 20, cy - 12), "$", fill=WHITE)
    pts = [(x0 + 110, y1 - 8), (x0 + 130, y1 - 22), (x0 + 148, y1 - 16),
           (x0 + 166, y1 - 30)]
    d.line(pts, fill=(80, 220, 120), width=3)
    d.polygon([(x0 + 160, y1 - 36), (x0 + 172, y1 - 32), (x0 + 162, y1 - 24)],
              fill=(80, 220, 120))

# ---- the 45 stories (verified 29 Nov ~08:00 WIB) ----

LEADS = [
    {
        "num": 1, "kicker": "SPAIN  •  ELECTION DAY", "scene": "spain",
        "head": "SPAIN VOTES",
        "body": ("Snap general election today: polls 09:00-20:00 CET, "
                 "38.7m eligible, 350 seats, 176 for a majority. Final "
                 "polls: PP 31.4%, PSOE 29.1%, Vox 17.9%."),
        "body2": ("Sanchez's 8 years at stake; Vox may enter government, "
                  "first time since Franco."),
        "src": "REUTERS", "tag": "POLLS CLOSE 20:00 CET - RESULTS TONIGHT",
        "tagcol": GOLD_DK,
    },
    {
        "num": 2, "kicker": "LOS ANGELES  •  EARTHQUAKE", "scene": "quake",
        "head": "LA QUAKE: M5.0",
        "body": ("M5.0 off Manhattan Beach, Sat 09:30 PT, ~40 aftershocks, "
                 "largest 4.5. Chevron El Segundo safety flaring - "
                 "not an explosion."),
        "body2": ("LAX Terminal 7 windows shattered. No major damage, "
                  "no injuries reported."),
        "src": "USGS / REUTERS", "tag": "SAT 28 NOV",
        "tagcol": (90, 86, 76),
    },
    {
        "num": 3, "kicker": "MYANMAR  •  AIRSTRIKES", "scene": "myanmar",
        "head": "MYANMAR STRIKES",
        "body": ("Wedding venue in Moe Bye: 21 killed incl. 5 children. "
                 "Mrauk-U market ~9-10 killed. School Thu: 29-30 killed. "
                 "60+ dead in 3 days."),
        "body2": ("A week after the ICJ genocide finding. "
                  "Tolls witness-reported."),
        "src": "AFP / BBC", "tag": "REPORTED - UNVERIFIED",
        "tagcol": RED,
    },
    {
        "num": 4, "kicker": "TAIWAN  •  ELECTION + REFERENDUM", "scene": "taiwan",
        "head": "TAIWAN VOTES",
        "body": ("KMT wins 11 of 22 mayor/county posts, DPP 10. Nuclear "
                 "referendum PASSES 62%: 7,434,677 yes vs 4,557,768 no."),
        "body2": ("China sends 33 warplanes + 8 warships around the island "
                  "as results land."),
        "src": "REUTERS / AP", "tag": "RESULTS IN",
        "tagcol": (20, 110, 40),
    },
]

NUMBERS = [
    ("38.7m", "VOTERS, SPAIN"),
    ("M5.0", "LA QUAKE"),
    ("21", "KILLED, MOE BYE"),
    ("62%", "TAIWAN YES"),
    ("10", "KILLED, KUNAR"),
    ("2-2", "GUKESH-SINDAROV"),
    ("$13.1bn", "BLACK FRIDAY"),
    ("1,246", "DRONES CLAIMED"),
]

PICTURED = [
    {"num": 5, "pic": "kunar", "region": "AFGHANISTAN",
     "head": "Kunar blast: 10 killed",
     "body": "Most of them children, ~110 hurt. Funerals held Saturday.",
     "src": "AP"},
    {"num": 6, "pic": "davis", "region": "TENNIS",
     "head": "Davis Cup: Spain in final",
     "body": "Spain beats Britain 2-0 in Bologna. Jodar 6-2 7-5, Alcaraz 6-2 6-1.",
     "src": "REUTERS"},
    {"num": 7, "pic": "chess", "region": "CHESS",
     "head": "Gukesh-Sindarov: 2-2",
     "body": "Game 4, 34-move draw after the 9.Qb1 novelty.",
     "src": "CHESS.COM / FIDE"},
    {"num": 8, "pic": "gaza", "region": "GAZA",
     "head": "Gaza: 2 MSF staff funerals",
     "body": "Killed Fri night outside Gaza City clinic. MSF toll in Gaza now 17.",
     "src": "MSF / AP"},
    {"num": 9, "pic": "hormuz", "region": "STRAIT OF HORMUZ",
     "head": "Hormuz: 2 tankers hit",
     "body": "IRGC: tankers hit mines near Khasab; drone claim unconfirmed.",
     "src": "REUTERS"},
    {"num": 10, "pic": "kuwait", "region": "KUWAIT",
     "head": "Kuwait: 2 technicians dead",
     "body": "Italians Saccoccio, 65, and Lo Russo, 36, killed by drone debris.",
     "src": "AP"},
    {"num": 11, "pic": "cloud", "region": "CYBER",
     "head": "Cloud One breach",
     "body": "Hackers hit USAF flagship cloud platform: Microsoft, Amazon.",
     "src": "REUTERS"},
    {"num": 12, "pic": "netanyahu", "region": "ISRAEL",
     "head": "Netanyahu offers rotation",
     "body": "Rotating premiership, Eisenkot first. Talks stalled over rotation.",
     "src": "AP"},
    {"num": 13, "pic": "laser", "region": "UKRAINE",
     "head": "Ukraine laser downs drone",
     "body": "First claimed laser kill of a Russian jet drone. Russia: 1,246 downed.",
     "src": "REUTERS"},
    {"num": 14, "pic": "blackfriday", "region": "MARKETS",
     "head": "Black Friday: $13.1bn",
     "body": "FRI 27 NOV sales, reported Sat: online +11.1%. S&P +1.6%.",
     "src": "ADOBE / REUTERS"},
]

LIST_ITEMS = [
    (15, "Costa Rica bars UN rapporteur Albanese after 2-night hold."),
    (16, "NZ count: coalition 65/130, one short; Opportunity kingmaker."),
    (17, "Germany passes record EUR 556bn 2027 budget, 317-260."),
    (18, "Victoria: Liberals end 12 years of Labor; Wilson premier."),
    (19, "Kenya: Mackenzie guilty over 123 Shakahola cult deaths."),
    (20, "Karachi collapse toll 11 after 3 more bodies found Sat."),
    (21, "Houthi missile at Riyadh intercepted; Saudis hit back."),
    (22, "US disables Pacific Archer breaching the Iran blockade."),
    (23, "EU budget talks collapse over budget + $49bn Ukraine loan."),
    (24, "Zelensky criticises Trump's 'friendship' with Putin."),
    (25, "UN peacekeepers preparing to leave southern Lebanon."),
    (26, "UN warns hunger will deepen in the Middle East."),
    (27, "South Sudan voter registration closes; polls 11 Feb 2027."),
    (28, "Peru helicopter crashes in VRAEM rescue mission, 8 killed."),
    (29, "El Nino rains flood cities in Peru and Ecuador."),
    (30, "Canary Islands: 8 bodies found on a migrant boat."),
    (31, "Argentina bans central bank printing money for government."),
    (32, "Tribunal rejects bid to halt Falklands oil drilling, 18-3."),
    (33, "India: delimitation bill changes seats of 97 MPs."),
    (34, "Canada court largely upholds Quebec symbols ban."),
    (35, "US draws up 'black-level' catastrophic cyber-attack plan."),
    (36, "BepiColombo reaches Mercury after glitch (ESA)."),
    (37, "Brazil names a new finance minister."),
    (38, "Recruiters lured Brazilians to fight for Russia, stole pay."),
    (39, "Senegal's young risk their lives to reach Europe."),
    (40, "US economy grew 4.3% in Q3; Dec Fed rise ~98% priced."),
    (41, "Two American Airlines jets clip wingtips in Washington."),
    (42, "Japan holds missile training in India."),
    (43, "S&P cuts France's outlook to negative."),
    (44, "$700m NATO-backed air defence funding."),
    (45, "Pakistan-Saudi-Turkiye defence talks."),
]

TIMELINE = [
    ("01:00 UTC", "FRI", "NZ count out"),
    ("09:30 PT", "SAT", "LA quake M5.0"),
    ("09:00 CET", "SUN", "Spain polls open"),
    ("20:00 CET", "SUN", "Spain polls close"),
    ("ALL DAY", "SUN", "Taiwan results"),
    ("TONIGHT", "SUN", "Spain results due"),
]

PINS = [
    (1, "Spain", 0.44, 0.33), (2, "LA", 0.13, 0.42),
    (3, "Myanmar", 0.78, 0.52), (4, "Taiwan", 0.86, 0.44),
    (5, "Kunar", 0.70, 0.38), (6, "Bologna", 0.49, 0.30),
    (7, "Chess", 0.60, 0.28), (8, "Gaza", 0.58, 0.47),
    (9, "Hormuz", 0.64, 0.48), (10, "Kuwait", 0.62, 0.42),
    (11, "Cloud One", 0.16, 0.34), (12, "Israel", 0.53, 0.40),
    (13, "Ukraine", 0.58, 0.18), (14, "US mkts", 0.20, 0.38),
]

# ---- page sections ----

SCENES = {}
PICS = {}


def draw_masthead(d, F):
    d.rectangle([0, 0, W, 72], fill=BLACK)
    d.rectangle([0, 69, W, 72], fill=GOLD)
    title = "ONE DAY ON EARTH"
    tw = d.textlength(title, font=F["mast"])
    d.text(((W - tw) / 2, 6), title, font=F["mast"], fill=CREAM)
    sub = "SUNDAY 29 NOVEMBER 2026  •  45 STORIES  •  12 REGIONS  •  ALL TIMES UTC"
    sw = d.textlength(sub, font=F["mast_sm"])
    d.text(((W - sw) / 2, 52), sub, font=F["mast_sm"], fill=(255, 196, 0))


def draw_quad(d, F):
    y0, y1 = 72, 500
    gx, gy = 8, 8
    cw = (W - 3 * gx) // 2
    ch = (y1 - y0 - 3 * gy) // 2
    for i, lead in enumerate(LEADS):
        cx = gx + (i % 2) * (cw + gx)
        cy = y0 + gy + (i // 2) * (ch + gy)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=PAPER,
                    outline=BLACK, width=2)
        # number badge + kicker
        d.rectangle([cx, cy, cx + 34, cy + 22], fill=BLACK)
        d.text((cx + 12, cy + 4), str(lead["num"]), font=F["kicker"],
               fill=(255, 196, 0))
        d.text((cx + 40, cy + 5), lead["kicker"], font=F["kicker"],
               fill=GOLD_DK)
        # scene on top
        sx0, sy0 = cx + 6, cy + 26
        sx1, sy1 = cx + cw - 6, cy + 112
        d.rectangle([sx0, sy0, sx1, sy1], outline=BLACK, width=1)
        SCENES[lead["scene"]](d, (sx0, sy0, sx1, sy1))
        # headline + body
        ty = sy1 + 4
        d.text((cx + 8, ty), lead["head"], font=F["head"], fill=INK)
        ty += 20
        ty = draw_wrapped(d, cx + 8, ty, lead["body"], F["body"], INK,
                          cw - 16, leading=13, max_lines=2)
        ty = draw_wrapped(d, cx + 8, ty, lead["body2"], F["body"], INK,
                          cw - 16, leading=13, max_lines=1)
        # source + tag at the bottom
        d.text((cx + 8, cy + ch - 18), lead["src"], font=F["tiny"],
               fill=GREY)
        tag = lead["tag"]
        tw = d.textlength(tag, font=F["tiny"])
        d.rectangle([cx + cw - tw - 14, cy + ch - 20,
                     cx + cw - 6, cy + ch - 4], fill=lead["tagcol"])
        d.text((cx + cw - tw - 10, cy + ch - 18), tag, font=F["tiny"],
               fill=CREAM if lead["tagcol"] in (RED, BLACK) else BLACK)


def draw_numbers(d, F):
    y0, y1 = 500, 548
    d.rectangle([0, y0, W, y1], fill=BLACK)
    d.rectangle([0, y0, W, y0 + 3], fill=GOLD)
    d.rectangle([0, y1 - 3, W, y1], fill=GOLD)
    d.text((12, y0 + 8), "BY THE NUMBERS", font=F["kicker"],
           fill=(255, 196, 0))
    cell = (W - 170) // 8
    for i, (num, lab) in enumerate(NUMBERS):
        x = 170 + i * cell
        nw = d.textlength(num, font=F["num_big"])
        d.text((x + (cell - nw) / 2, y0 + 4), num, font=F["num_big"],
               fill=CREAM)
        lw = d.textlength(lab, font=F["num_lab"])
        d.text((x + (cell - lw) / 2, y0 + 30), lab, font=F["num_lab"],
               fill=(200, 200, 190))
        if i:
            d.line([(x - 4, y0 + 8), (x - 4, y1 - 8)], fill=(70, 70, 70))

def draw_pictured(d, F):
    y0, y1 = 548, 736
    d.text((12, y0 + 4), "ALSO TODAY", font=F["kicker"], fill=GOLD_DK)
    d.line([(108, y0 + 11), (W - 12, y0 + 11)], fill=GOLD, width=2)
    gx, gy = 8, 8
    cw = (W - 6 * gx) // 5
    ch = (y1 - y0 - 22 - 2 * gy) // 2
    for i, st in enumerate(PICTURED):
        cx = gx + (i % 5) * (cw + gx)
        cy = y0 + 22 + (i // 5) * (ch + gy)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=PAPER,
                    outline=BLACK, width=1)
        # pictogram strip
        px0, py0 = cx + 4, cy + 4
        px1, py1 = cx + cw - 4, cy + 36
        d.rectangle([px0, py0, px1, py1], outline=BLACK, width=1)
        PICS[st["pic"]](d, (px0, py0, px1, py1))
        # number badge + region + source over the pictogram
        d.rectangle([cx + 26, cy + 4, cx + cw - 4, cy + 20], fill=CREAM)
        d.rectangle([cx + 4, cy + 4, cx + 26, cy + 20], fill=BLACK)
        d.text((cx + 11, cy + 6), str(st["num"]), font=F["tiny"],
               fill=(255, 196, 0))
        d.text((cx + 30, cy + 6), st["region"] + "  •  " + st["src"],
               font=F["tiny"], fill=GOLD_DK)
        ty = cy + 39
        ty = draw_wrapped(d, cx + 6, ty, st["head"], F["head_sm"], INK,
                          cw - 12, leading=12, max_lines=1)
        draw_wrapped(d, cx + 6, ty, st["body"], F["body_sm"], INK,
                     cw - 12, leading=10, max_lines=2)


def draw_list(d, F):
    y0, y1 = 736, 876
    d.text((12, y0 + 4), "THE REST OF THE DAY  •  15-45", font=F["kicker"],
           fill=GOLD_DK)
    d.line([(238, y0 + 11), (W - 12, y0 + 11)], fill=GOLD, width=2)
    cols = 3
    cw = (W - 24) // cols
    counts = [11, 10, 10]
    idx = 0
    for c in range(cols):
        x = 12 + c * cw
        y = y0 + 20
        for _ in range(counts[c]):
            num, text = LIST_ITEMS[idx]
            idx += 1
            d.text((x, y), "%d." % num, font=F["list_b"], fill=GOLD_DK)
            draw_wrapped(d, x + 22, y, text, F["tiny"], INK, cw - 30,
                         leading=11, max_lines=1)
            y += 11
        if c < cols - 1:
            d.line([(x + cw - 4, y0 + 20), (x + cw - 4, y1 - 4)],
                   fill=(210, 200, 175))


def draw_map_timeline(d, F):
    y0, y1 = 876, 964
    d.line([(0, y0), (W, y0)], fill=GOLD, width=2)
    # --- world map (left, schematic continents) ---
    mx0, my0, mx1, my1 = 12, y0 + 6, 560, y1 - 6
    d.rectangle([mx0, my0, mx1, my1], fill=(214, 228, 240),
                outline=BLACK, width=1)
    d.text((mx0 + 6, my0 + 2), "WORLD  •  STORIES 1-14 PINNED",
           font=F["tiny"], fill=(40, 60, 90))
    # schematic continents (simple blobs)
    land = (150, 175, 140)
    d.polygon([(mx0 + 30, my0 + 30), (mx0 + 90, my0 + 22), (mx0 + 120, my0 + 44),
               (mx0 + 100, my0 + 70), (mx0 + 50, my0 + 68)], fill=land)  # N America
    d.polygon([(mx0 + 90, my0 + 60), (mx0 + 130, my0 + 58), (mx0 + 128, my0 + 70),
               (mx0 + 100, my0 + 72)], fill=land)  # S America
    d.polygon([(mx0 + 250, my0 + 26), (mx0 + 300, my0 + 22), (mx0 + 320, my0 + 44),
               (mx0 + 290, my0 + 58), (mx0 + 258, my0 + 50)], fill=land)  # Europe
    d.polygon([(mx0 + 280, my0 + 48), (mx0 + 330, my0 + 46), (mx0 + 340, my0 + 66),
               (mx0 + 300, my0 + 70), (mx0 + 282, my0 + 60)], fill=land)  # Africa
    d.polygon([(mx0 + 350, my0 + 24), (mx0 + 470, my0 + 20), (mx0 + 520, my0 + 44),
               (mx0 + 480, my0 + 70), (mx0 + 380, my0 + 62)], fill=land)  # Asia
    d.polygon([(mx0 + 470, my0 + 58), (mx0 + 520, my0 + 58), (mx0 + 515, my0 + 70),
               (mx0 + 475, my0 + 70)], fill=land)  # Australia
    for num, name, fx, fy in PINS:
        px = mx0 + int(fx * (mx1 - mx0))
        py = my0 + int(fy * (my1 - my0))
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=BLACK)
        d.text((px - 3, py - 6), str(num), font=F["tiny"], fill=WHITE)
    # --- UTC timeline (right) ---
    tx0 = 576
    d.text((tx0, y0 + 4), "THE DAY IN UTC", font=F["kicker"], fill=GOLD_DK)
    d.line([(tx0, y0 + 22), (tx0, y1 - 8)], fill=GOLD, width=2)
    ty = y0 + 22
    for when, day, what in TIMELINE:
        d.ellipse([tx0 - 4, ty + 2, tx0 + 4, ty + 10], fill=GOLD_DK)
        d.text((tx0 + 12, ty), when, font=F["list_b"], fill=INK)
        d.text((tx0 + 108, ty), day, font=F["list_b"], fill=GOLD_DK)
        d.text((tx0 + 150, ty), what, font=F["list"], fill=INK)
        ty += 10


def draw_footer(d, F):
    y0, y1 = 964, 1024
    d.rectangle([0, y0, W, y1], fill=BLACK)
    d.rectangle([0, y0, W, y0 + 3], fill=GOLD)
    d.text((12, y0 + 6),
           "DATE RULE: this page sums up SUNDAY 29 NOVEMBER 2026 - Sunday's events plus",
           font=F["foot"], fill=CREAM)
    d.text((12, y0 + 19),
           "Saturday's events first reported in Sunday's editions. Overnight stories are dated honestly in the timeline.",
           font=F["foot"], fill=CREAM)
    d.text((12, y0 + 32),
           "NOT ON THIS PAGE: Spain's election RESULT (polls close 20:00 CET, results tonight)  •  Macy's parade do-over (28 Nov)",
           font=F["foot"], fill=(200, 200, 190))
    d.text((12, y0 + 45),
           "Myanmar tolls: REPORTED, unverified.  •  ONE DAY ON EARTH  •  45 stories, 12 regions.",
           font=F["foot"], fill=(255, 196, 0))

# ---- corrected scene versions (box-relative heights; override above) ----

def scene_quake(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (150, 190, 220), (90, 130, 170))
    sun(d, x1 - 60, y0 + 24, 16, col=(255, 240, 180))
    bh = y1 - y0
    building(d, x0 + 120, y0 + 30, 46, bh - 44, (120, 120, 130))
    building(d, x0 + 180, y0 + 16, 52, bh - 30, (90, 95, 110))
    building(d, x0 + 248, y0 + 36, 44, bh - 50, (140, 140, 150))
    building(d, x0 + 306, y0 + 24, 48, bh - 38, (105, 108, 120))
    building(d, x0 + 368, y0 + 38, 46, bh - 52, (130, 130, 140))
    d.rectangle([x0, y1 - 12, x1, y1], fill=(70, 60, 45))
    d.line([(x0 + 60, y1 - 12), (x0 + 72, y1 - 6), (x0 + 66, y1)],
           fill=(40, 30, 20), width=2)
    d.line([(x0 + 300, y1 - 12), (x0 + 312, y1 - 5), (x0 + 306, y1)],
           fill=(40, 30, 20), width=2)
    d.rectangle([x0 + 8, y0 + 6, x0 + 108, y0 + 26], fill=BLACK)
    d.text((x0 + 13, y0 + 9), "M5.0", fill=(255, 220, 90))


def pic_chess(d, box):
    x0, y0, x1, y1 = box
    sq = 9
    for r in range(4):
        for c in range(8):
            col = CREAM if (r + c) % 2 == 0 else (60, 45, 30)
            d.rectangle([x0 + c * sq, y0 + r * sq,
                         x0 + (c + 1) * sq, y0 + (r + 1) * sq], fill=col)
    d.ellipse([x0 + 90, y0 + 6, x0 + 118, y0 + 30], fill=BLACK)
    d.rectangle([x0 + 90, y0 + 30, x0 + 118, y0 + 36], fill=BLACK)
    d.ellipse([x0 + 130, y0 + 8, x0 + 154, y0 + 30], fill=WHITE,
              outline=BLACK, width=2)
    d.rectangle([x0 + 130, y0 + 30, x0 + 154, y0 + 36], fill=WHITE,
                outline=BLACK)


def pic_kuwait(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (220, 200, 160), (190, 170, 130))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 2
    d.arc([cx - 26, cy - 14, cx + 26, cy + 16], 180, 360, fill=GOLD_DK,
          width=5)
    d.rectangle([cx - 30, cy - 2, cx + 30, cy + 4], fill=GOLD_DK)
    d.rectangle([cx - 3, cy - 14, cx + 3, cy + 2], fill=GOLD_DK)
    d.text((x0 + 4, y0 + 2), "TECH", fill=INK)


def pic_cloud(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (180, 200, 230), (140, 170, 210))
    cx, cy = (x0 + x1) // 2 - 10, (y0 + y1) // 2 + 2
    d.ellipse([cx - 40, cy - 12, cx - 4, cy + 14], fill=WHITE)
    d.ellipse([cx - 18, cy - 20, cx + 22, cy + 14], fill=WHITE)
    d.ellipse([cx + 8, cy - 10, cx + 40, cy + 14], fill=WHITE)
    d.rectangle([cx + 34, cy - 6, cx + 58, cy + 16], fill=GOLD, outline=BLACK)
    d.arc([cx + 34, cy - 6, cx + 58, cy + 16], 90, 270, fill=BLACK, width=2)
    d.ellipse([cx + 42, cy - 1, cx + 50, cy + 7], fill=BLACK)


def pic_laser(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (40, 40, 70), (20, 20, 40))
    d.line([(x0 + 6, y1 - 8), (x1 - 30, y0 + 12)], fill=(255, 60, 60),
           width=3)
    d.line([(x0 + 6, y1 - 8), (x1 - 30, y0 + 12)], fill=(255, 200, 80),
           width=1)
    cx, cy = x1 - 26, y0 + 12
    d.polygon([(cx - 14, cy), (cx + 14, cy), (cx + 6, cy + 5),
               (cx - 6, cy + 5)], fill=(120, 120, 130))
    d.polygon([(cx - 20, cy - 2), (cx - 26, cy + 8), (cx - 14, cy + 4)],
              fill=(255, 120, 30))


def pic_blackfriday(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (30, 30, 40), (60, 50, 70))
    cx, cy = (x0 + x1) // 2 - 30, (y0 + y1) // 2
    d.polygon([(cx - 24, cy - 14), (cx + 24, cy - 14), (cx + 18, cy + 18),
               (cx - 18, cy + 18)], fill=(198, 12, 48))
    d.arc([cx - 12, cy - 14, cx + 12, cy - 2], 180, 360, fill=CREAM, width=3)
    d.text((cx - 20, cy - 12), "$", fill=WHITE)
    pts = [(x0 + 110, y1 - 8), (x0 + 130, y1 - 22), (x0 + 148, y1 - 16),
           (x0 + 166, y1 - 30)]
    d.line(pts, fill=(80, 220, 120), width=3)
    d.polygon([(x0 + 160, y1 - 36), (x0 + 172, y1 - 32), (x0 + 162, y1 - 24)],
              fill=(80, 220, 120))


SCENES["quake"] = scene_quake
PICS["chess"] = pic_chess
PICS["kuwait"] = pic_kuwait
PICS["cloud"] = pic_cloud
PICS["laser"] = pic_laser
PICS["blackfriday"] = pic_blackfriday

# ---- render + entrypoint ----

def add_grain(img, seed=SEED):
    """Seeded paper grain: deterministic, pushes PNG size up."""
    from PIL import ImageDraw

    rng = random.Random(seed)
    d = ImageDraw.Draw(img)
    for _ in range(60000):
        x = rng.randrange(W)
        y = rng.randrange(H)
        v = rng.randrange(-14, 15)
        base = img.getpixel((x, y))
        d.point((x, y), fill=tuple(max(0, min(255, c + v)) for c in base))
    return img


def render():
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    F = load_fonts()
    draw_masthead(d, F)
    draw_quad(d, F)
    draw_numbers(d, F)
    draw_pictured(d, F)
    draw_list(d, F)
    draw_map_timeline(d, F)
    draw_footer(d, F)
    d.rectangle([0, 0, W - 1, H - 1], outline=BLACK, width=2)
    add_grain(img)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        from PIL import Image  # noqa: F401
    except Exception:
        here = os.path.dirname(os.path.abspath(__file__))
        bundled = os.path.join(here, "entry.png")
        shutil.copyfile(bundled, out_path)
        return
    img = render()
    img.save(out_path, format="PNG")


# ---- scene helpers + lead scenes (supplied here, box-relative) ----

def sky2(d, box, top, bot):
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        c = tuple(int(top[j] + (bot[j] - top[j]) * t) for j in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def sun2(d, cx, cy, r, col=(255, 214, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col,
              outline=(230, 170, 40))


def building2(d, x, y, w, h, col):
    d.rectangle([x, y, x + w, y + h], fill=col, outline=BLACK, width=1)
    for r in range(3):
        for c in range(3):
            d.rectangle([x + 5 + c * (w // 3), y + 5 + r * (h // 3),
                         x + 5 + c * (w // 3) + 7, y + 5 + r * (h // 3) + 7],
                        fill=(255, 230, 120))


def scene_spain(d, box):
    x0, y0, x1, y1 = box
    sky2(d, box, (250, 210, 110), (238, 170, 60))
    sun2(d, x1 - 52, y0 + 28, 18)
    d.rectangle([x0, y1 - 26, x1, y1 - 17], fill=(198, 12, 48))
    d.rectangle([x0, y1 - 17, x1, y1 - 8], fill=(255, 196, 0))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(198, 12, 48))
    # ballot box with a slip going in
    bx0, bx1 = x0 + 18, x0 + 150
    d.rectangle([bx0 + 8, y0 + 26, bx1 - 8, y1 - 30], fill=(120, 70, 40),
                outline=BLACK, width=2)
    d.rectangle([bx0 + 8, y0 + 26, bx1 - 8, y0 + 38], fill=(90, 50, 28))
    cx = (bx0 + bx1) // 2
    d.polygon([(cx - 20, y0 + 28), (cx + 8, y0 + 4), (cx + 24, y0 + 10),
               (cx + 2, y0 + 28)], fill=(198, 12, 48))
    d.polygon([(cx + 2, y0 + 28), (cx + 24, y0 + 10), (cx + 30, y0 + 20),
               (cx + 14, y0 + 28)], fill=(255, 196, 0))
    d.text((cx - 8, y0 + 44), "VOTE", fill=CREAM)
    for i, vx in enumerate((x0 + 210, x0 + 270, x0 + 330, x0 + 390)):
        d.ellipse([vx - 10, y0 + 32, vx + 10, y0 + 52], fill=(240, 200, 160),
                  outline=BLACK)
        d.polygon([(vx - 14, y1 - 28), (vx + 14, y1 - 28), (vx + 8, y0 + 54),
                   (vx - 8, y0 + 54)],
                  fill=[(30, 80, 140), (178, 34, 34), (40, 110, 60),
                        (90, 60, 120)][i])
    d.rectangle([x0 + 398, y0 + 10, x1 - 10, y0 + 36], fill=BLACK)
    d.text((x0 + 404, y0 + 15), "350 SEATS", fill=(255, 196, 0))


def scene_myanmar(d, box):
    x0, y0, x1, y1 = box
    sky2(d, box, (240, 180, 120), (200, 120, 70))
    sun2(d, x1 - 60, y0 + 26, 16, col=(255, 120, 60))
    d.polygon([(x0 + 20, y1 - 30), (x0 + 110, y0 + 28), (x0 + 200, y1 - 30)],
              fill=(150, 40, 40))
    d.polygon([(x0 + 60, y1 - 30), (x0 + 130, y0 + 48), (x0 + 200, y1 - 30)],
              fill=(120, 30, 30))
    d.rectangle([x0 + 30, y1 - 32, x0 + 190, y1 - 22], fill=(90, 50, 30))
    for cx, cy, r in ((x0 + 300, y0 + 66, 20), (x0 + 330, y0 + 44, 26),
                      (x0 + 362, y0 + 24, 22)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 85, 80))
    d.polygon([(x0 + 290, y1 - 22), (x0 + 320, y0 + 72), (x0 + 350, y1 - 22)],
              fill=(230, 120, 30))
    d.polygon([(x0 + 305, y1 - 22), (x0 + 325, y0 + 82), (x0 + 345, y1 - 22)],
              fill=(255, 200, 60))
    d.rectangle([x0 + 412, y0 + 8, x1 - 8, y0 + 28], fill=BLACK)
    d.text((x0 + 418, y0 + 12), "REPORTED", fill=(255, 200, 60))


def scene_taiwan(d, box):
    x0, y0, x1, y1 = box
    sky2(d, box, (140, 190, 230), (70, 130, 190))
    sun2(d, x0 + 56, y0 + 24, 16)
    d.rectangle([x0 + 130, y0 + 12, x0 + 250, y1 - 12], fill=CREAM,
                outline=BLACK, width=2)
    d.rectangle([x0 + 142, y0 + 24, x0 + 168, y0 + 50], fill=WHITE,
                outline=BLACK, width=2)
    d.line([(x0 + 144, y0 + 38), (x0 + 154, y0 + 48), (x0 + 168, y0 + 26)],
           fill=(20, 130, 40), width=4)
    d.text((x0 + 176, y0 + 26), "YES 62%", fill=(20, 110, 40))
    d.text((x0 + 142, y0 + 52), "NUCLEAR", fill=INK)
    d.text((x0 + 142, y0 + 62), "REFERENDUM", fill=INK)
    for cx, cy in ((x0 + 320, y0 + 28), (x0 + 380, y0 + 48), (x0 + 440, y0 + 26)):
        d.polygon([(cx - 22, cy), (cx + 22, cy), (cx + 8, cy + 6),
                   (cx - 8, cy + 6)], fill=(60, 60, 70))
        d.polygon([(cx - 4, cy - 8), (cx + 4, cy - 8), (cx, cy)],
                  fill=(60, 60, 70))
    d.rectangle([x0 + 300, y1 - 24, x1 - 8, y1 - 4], fill=BLACK)
    d.text((x0 + 306, y1 - 21), "33 PLANES + 8 SHIPS", fill=CREAM)


SCENES.update({
    "spain": scene_spain, "quake": scene_quake,
    "myanmar": scene_myanmar, "taiwan": scene_taiwan,
})
def pic_chess(d, box):
    x0, y0, x1, y1 = box
    sq = 8
    for r in range(4):
        for c in range(8):
            col = CREAM if (r + c) % 2 == 0 else (60, 45, 30)
            d.rectangle([x0 + c * sq, y0 + r * sq,
                         x0 + (c + 1) * sq, y0 + (r + 1) * sq], fill=col)
    d.ellipse([x0 + 80, y0 + 4, x0 + 104, y0 + 24], fill=BLACK)
    d.rectangle([x0 + 80, y0 + 24, x0 + 104, y0 + 32], fill=BLACK)
    d.ellipse([x0 + 116, y0 + 6, x0 + 140, y0 + 24], fill=WHITE,
              outline=BLACK, width=2)
    d.rectangle([x0 + 116, y0 + 24, x0 + 140, y0 + 32], fill=WHITE,
                outline=BLACK)


def pic_gaza(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (90, 90, 110), (50, 50, 70))
    d.rectangle([x0, y1 - 10, x1, y1], fill=(40, 40, 50))
    cx = (x0 + x1) // 2
    d.rectangle([cx - 4, y0 + 20, cx + 4, y1 - 10], fill=CREAM)
    d.ellipse([cx - 7, y0 + 6, cx + 7, y0 + 20], fill=(255, 190, 60))
    d.ellipse([cx - 3, y0 + 10, cx + 3, y0 + 18], fill=(255, 230, 140))
    d.text((x0 + 6, y0 + 4), "MSF", fill=WHITE)


def pic_hormuz(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (150, 190, 220), (200, 220, 240))
    waves(d, (x0, y0 + 20, x1, y1), col=(180, 220, 250))
    cx, cy = (x0 + x1) // 2, y0 + 22
    d.rectangle([cx - 60, cy - 4, cx + 60, cy + 10], fill=(140, 40, 40),
                outline=BLACK)
    d.rectangle([cx - 20, cy - 16, cx + 30, cy - 4], fill=(180, 60, 50),
                outline=BLACK)
    d.line([(cx - 40, cy - 16), (cx - 40, cy - 22)], fill=BLACK, width=2)
    d.polygon([(cx + 40, y0 + 2), (cx + 56, y0 + 14), (cx + 66, y0 + 2)],
              fill=(230, 120, 30))


def pic_kuwait(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (220, 200, 160), (190, 170, 130))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 2
    d.arc([cx - 26, cy - 14, cx + 26, cy + 14], 180, 360, fill=GOLD_DK,
          width=5)
    d.rectangle([cx - 30, cy - 2, cx + 30, cy + 4], fill=GOLD_DK)
    d.rectangle([cx - 3, cy - 14, cx + 3, cy + 2], fill=GOLD_DK)
    d.text((x0 + 4, y0 + 2), "TECH", fill=INK)


def pic_cloud(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (180, 200, 230), (140, 170, 210))
    cx, cy = (x0 + x1) // 2 - 10, (y0 + y1) // 2 + 2
    d.ellipse([cx - 40, cy - 12, cx - 4, cy + 14], fill=WHITE)
    d.ellipse([cx - 18, cy - 18, cx + 22, cy + 14], fill=WHITE)
    d.ellipse([cx + 8, cy - 10, cx + 40, cy + 14], fill=WHITE)
    d.rectangle([cx + 34, cy - 6, cx + 58, cy + 14], fill=GOLD, outline=BLACK)
    d.arc([cx + 34, cy - 6, cx + 58, cy + 14], 90, 270, fill=BLACK, width=2)
    d.ellipse([cx + 42, cy - 1, cx + 50, cy + 7], fill=BLACK)


def pic_blackfriday(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (30, 30, 40), (60, 50, 70))
    cx, cy = (x0 + x1) // 2 - 30, (y0 + y1) // 2
    d.polygon([(cx - 24, cy - 14), (cx + 24, cy - 14), (cx + 18, cy + 16),
               (cx - 18, cy + 16)], fill=(198, 12, 48))
    d.arc([cx - 12, cy - 14, cx + 12, cy - 2], 180, 360, fill=CREAM, width=3)
    d.text((cx - 20, cy - 12), "$", fill=WHITE)
    pts = [(x0 + 110, y1 - 6), (x0 + 130, y1 - 18), (x0 + 148, y1 - 14),
           (x0 + 166, y1 - 26)]
    d.line(pts, fill=(80, 220, 120), width=3)
    d.polygon([(x0 + 160, y1 - 30), (x0 + 172, y1 - 26), (x0 + 162, y1 - 20)],
              fill=(80, 220, 120))


PICS.update({
    "kunar": pic_kunar, "davis": pic_davis, "chess": pic_chess,
    "gaza": pic_gaza, "hormuz": pic_hormuz, "kuwait": pic_kuwait,
    "cloud": pic_cloud, "netanyahu": pic_netanyahu,
    "laser": pic_laser, "blackfriday": pic_blackfriday,
})


if __name__ == "__main__":
    main()
