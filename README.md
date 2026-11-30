# ONE DAY ON EARTH — v3 "The World in One Day"

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/musemosmouses/news-image-20261129/rank.svg)](https://make.fun/c/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/musemosmouses/news-image-20261129/reward.svg)](https://make.fun/c/news-image-20261129)

One image that sums up the world news of Sunday 29 November 2026:
52 dated stories across 11 regions, drawn from scratch in Python
(stdlib + Pillow).

The lead story is the final result of the Spanish general election —
PP 132 seats, PSOE 116, Vox 52, a right bloc of 186 past the 176 majority —
plus the Hormuz tanker mining claim, Zelensky's ceasefire offer, Taiwan's
final count, Italy's 4th straight Davis Cup, Sindarov leading the chess
championship 3-2, and 37 more stories, with a six-box BY THE NUMBERS strip,
an 11-region strip, a UTC timeline, three hero cards with WHY IT MATTERS,
12 pictured cards, a world map with pins 1-15, a MONDAY WATCH forward
look, and a DATE CHECK footer stating the verification rule.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024 PNG, deterministic: two runs produce
byte-identical output). No network, no clock; the grain is seeded. If Pillow
is unavailable, the program copies the bundled `entry.png` instead.
