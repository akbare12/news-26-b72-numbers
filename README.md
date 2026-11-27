# The World in One Page — 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b72-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b72-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up world news on **Thursday 26 November 2026** —
**50 stories exactly: 3 heroes + 10 cards + 37 ALSO.**

## Layout V70

- **Masthead** — title, date (Thanksgiving Day), 50 STORIES count.
- **DATE CHECK (2 lines)** — every story happened or moved on Thu 26 Nov
  2026, except items tagged `[CL] 25 NOV`; plus the left-out list
  (COP31, Huawei verdict, Dow over 50,000, Shenzhou-24, Ofgem).
- **Left 55%** — tall world map with 12 pins at the stories' real
  coordinates, then 10 cards in a 2×5 grid below the map. Pin cities:
  New York, Khasab, Kyiv, Bogor, Pyongyang, Bangkok, London, Gaza,
  Oslo, Moscow, Bissau, Kinshasa.
- **Right 45%** — 3 hero bands stacked (Macy's 100th parade postponed;
  IRGC mine claim in Hormuz; markets rebound after the tariff salvo),
  then ALSO in 2 columns below the heroes.
- **Bottom** — timeline strip, then footer with the tag legend and sources.

## Tags

- `[C]` CONFIRMED · `[R]` REPORTED · `[CL]` CLAIM / 25 NOV EVENT.
  Every card and every ALSO item carries its tag; 25 Nov events are
  always `[CL]` + "25 Nov".

## Heroes

1. **Macy's 100th Thanksgiving Parade postponed** — first weather
   postponement in parade history; storm gusts 60 mph; new date
   Sat 28 Nov, 08:30 ET.
2. **IRGC: two tankers hit by mines** — claim near Khasab, Strait of
   Hormuz; one a 2M-barrel supertanker; Brent $93.8 (+0.9% Thu).
3. **Markets rebound after tariff salvo** — Trump's tariffs on
   14 partners land softer than feared; STOXX +1.6%, MSCI +0.4%.

## Build

```sh
python3 gen.py    # renders entry.png (1024x1024, Pillow, build-time only)
```

## Run

`main.py` is stdlib-only: it copies the committed `entry.png` into
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `out/`). It never runs `gen.py`.

```sh
python3 main.py
```

## Verification

- `entry.png`: 1024×1024 PNG, 50 stories (3 + 10 + 37).
- SHA-256: `2baa15a0adcef456080a750c434db02335e4e23d8e4eb6bfb429d85f5651838c`
- Size: `205074` bytes
- `gen.py` asserts (all passing): story count, duplicate scan over the
  full rendered corpus, banned phrases, Ras Tanura exactly 1×,
  Riyadh 0×, tags on every card/ALSO item, `[CL]` on every 25 Nov item,
  pin/dot/label geometry (12 pins; Moscow pin at real coords, 17.3px
  from Kyiv with dots r=8 staying clear), zero red pixels inside pin label boxes,
  hero label chips inside their art boxes, WHY fully above the stat bar,
  dividers clear of text.
- `main.py` verified in a stdlib-only venv (no Pillow): copy from a
  read-only repo copy into an empty output dir, byte-identical SHA-256.

## Sources

Reuters · AP · BBC · CNN · ONS · UKMTO · FCC · KCNA · Civitas Times ·
10things.news
