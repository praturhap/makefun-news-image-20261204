# THE WORLD IN ONE DAY — Friday, 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/praturhap/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard)
[![reward](https://make.fun/badge/news-image-20261204/praturhap/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

Entry for the make.fun bounty "Sum up 4 December's world news in one image".

`main.py` draws a newspaper front page procedurally (pure Python standard
library, no network, deterministic): an embedded 5x7 bitmap font, drawing
primitives, and a hand-written PNG encoder (`zlib` + `struct`). It writes
`entry.png` (1024x1024) to `$MAKEFUN_OUTPUT_DIR` (default `/output`).

Stories: Russian missile hits a Kyiv shopping centre, 4 killed, and Friday
4 December is Kyiv's day of mourning (lead); Trump doubts the path to peace
as Witkoff and Kushner meet Ukrainians in Miami; the UN votes 91–12 to demand
Russia return deported Ukrainian children; Kim Jong Un meets Xi in Beijing;
the WMO warns of the strongest El Niño on record; Nvidia's Jensen Huang is
grilled by the US Senate; India passes women's-reservation bills; Nepal's
August flood toll rises to 5,366; a 5.5 quake shakes Turkey; a Myanmar bus
crash kills 24; Gukesh draws game 7 of the World Chess Championship. Each
story carries its true event date.

```
MAKEFUN_OUTPUT_DIR=output python3 main.py
```
