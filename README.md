# One Day on Earth — Sunday 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/musemosmouses/news-image-20261129/rank.svg)](https://make.fun/c/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/musemosmouses/news-image-20261129/reward.svg)](https://make.fun/c/news-image-20261129)

A one-page newspaper front page summing up the world's news of
**Sunday 29 November 2026**, drawn deterministically by `main.py`
into a single 1024×1024 PNG. Entry for the make.fun bounty
[news-image-20261129](https://make.fun/c/news-image-20261129)
("Sum up 29 November's world news in one image", $100 prize pool).

## What is on the page

**Masthead** — "ONE DAY ON EARTH", Sunday 29 November 2026,
45 stories, 12 regions, all times UTC.

**The four pictured leads (2×2 quad)** — each with a drawn scene,
headline, short body, source and tag:

1. **Spain votes** — snap general election, polls 09:00–20:00 CET,
   38.7m eligible, 350 seats. Final pre-vote polls only
   (PP 31.4%, PSOE 29.1%, Vox 17.9%) — **no result is claimed**:
   polls close 20:00 CET, results tonight.
2. **LA quake** — M5.0 off Manhattan Beach, Sat 09:30 PT,
   ~40 aftershocks, Chevron El Segundo safety flaring (not an
   explosion), LAX Terminal 7 windows shattered, no injuries.
3. **Myanmar strikes** — 21 killed at a Moe Bye wedding venue
   incl. 5 children, ~9–10 at a Mrauk-U market, 29–30 at a school;
   60+ dead in 3 days. Tolls are **witness-reported, unverified**
   (tagged REPORTED).
4. **Taiwan votes** — KMT 11 of 22 mayor/county posts, DPP 10;
   nuclear referendum passes 62%; China sends 33 warplanes
   + 8 warships.

**By the numbers** — 38.7m voters · M5.0 · 21 killed in Moe Bye ·
62% Taiwan yes · 10 killed in Kunar · 2–2 Gukesh–Sindarov ·
$13.1bn Black Friday · 1,246 drones claimed.

**Also today (10 pictured stories, 5–14)** — Kunar blast,
Davis Cup (Spain into the final), Gukesh–Sindarov Game 4,
Gaza funerals for 2 MSF staff, Hormuz tankers hit by mines,
Kuwait technicians killed, Cloud One breach, Netanyahu's
rotation offer, Ukraine's laser drone kill, Black Friday's
$13.1bn record (Friday 27 Nov sales, reported Saturday).

**The rest of the day (numbered list, 15–45)** — Costa Rica,
New Zealand's official count, Germany's €556bn budget,
Victoria's landslide, Kenya's Shakahola verdict, Karachi,
Riyadh, the Iran blockade, EU budget talks, Zelensky,
Lebanon, Middle East hunger, South Sudan, Peru, the Canary
Islands, Argentina, India, Canada, US cyber planning,
BepiColombo at Mercury, Brazil, and more.

**World map + pins (1–14)** and a **UTC timeline** of the day,
plus a **footer date check** stating the rule and the exclusions.

## The date rule

This page sums up **Sunday 29 November 2026**: Sunday's events
plus Saturday's events first reported in Sunday's editions
(the LA quake, the Myanmar strikes, the Kunar funerals, the
Taiwan results, the Black Friday totals, the NZ count, the
Germany budget). Overnight stories are dated honestly in the
UTC timeline — e.g. Black Friday sales are dated
"FRI 27 NOV (reported Sat)".

**Not on this page:** Spain's election result (not known at
build time — polls close 20:00 CET Sunday); the Macy's parade
do-over (a 28 Nov event); the Kuwait drone strike (26 Nov);
the nor'easter storm itself (26–27 Nov). Myanmar tolls are
labelled REPORTED because they are witness-reported and
unverified.

## How to run

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` (1024×1024 PNG, about 470 KB).
Run it twice and the two files are byte-identical: the program
uses no network, no clock and no unseeded randomness
(fixed seed `20261129`, seeded paper grain).

If PIL is not importable, `main.py` falls back to copying the
bundled `entry.png` (rendered by this same program) to the
output path, so the result is byte-identical either way.

## Design

An original composition: a black masthead, a 2×2 quad of
pictured leads, a "By the numbers" strip, ten small pictured
stories, a numbered list of the remaining 31 stories, a
schematic world map with pins, a UTC timeline and a footer
date check. Palette: black `#111111`, saffron/gold `#C8901A`
rules, cream paper `#F6F0E1`, ink `#1A1A1A`. Every scene and
pictogram is drawn with PIL primitives — no photos, no
downloaded images, no network.

