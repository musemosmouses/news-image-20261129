# ONE DAY ON EARTH — v2 "Spain Decides"

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/musemosmouses/news-image-20261129/rank.svg)](https://make.fun/c/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/musemosmouses/news-image-20261129/reward.svg)](https://make.fun/c/news-image-20261129)

One image that sums up the world news of Sunday 29 November 2026:
45 stories across 12 regions, drawn from scratch in Python (stdlib + Pillow).

The lead story is the result of the Spanish general election — PP 133 seats,
PSOE 115, Vox 52, a right bloc of 187 past the 176 majority (98% counted) —
plus the LA M5.0 quake, the Myanmar airstrikes, Taiwan's election and nuclear
referendum, Italy's Davis Cup win, Sindarov leading the chess championship
3-2, and 31 more stories, with a BY THE NUMBERS strip, a world map with pins
1-14, a UTC timeline, and a footer stating the date rule.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024 PNG, deterministic: two runs produce
byte-identical output). No network, no clock; the grain is seeded. If Pillow
is unavailable, the program copies the bundled `entry.png` instead.
