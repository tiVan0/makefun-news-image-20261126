# The World in One Day — Thursday 26 November 2026 (v2)

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/tiVan0/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/tiVan0/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

A classic broadsheet that sums up the world's news of **Thursday 26 November
2026** in one 1024×1024 image: 55 stories, 15 drawn illustrations, a numbered
world map, a UTC timeline, a BY THE NUMBERS band, and a DATE CHECK box that
names the stories deliberately left out because they belong to an earlier day.

## What is in the picture

- **Masthead + giant date** — "THURSDAY 26 NOVEMBER 2026", with a deck line of
  the three leads: the Macy's parade grounding, India remembers 26/11, and
  the Gukesh–Sindarov draw.
- **3 big illustrated features** — Nor'easter winds of 60 mph ground the
  Macy's Thanksgiving Day Parade in New York on its 100th anniversary, the
  first weather delay in a century; India marks Constitution Day and 18 years
  since the 26/11 Mumbai attacks; Gukesh–Sindarov draw Game 3 in Geneva
  (1.5–1.5, 60 moves).
- **BY THE NUMBERS band** — 60 MPH, €45BN, 3.25%, 18 YRS, +12.2%, 250.
- **12 illustrated secondaries** — EU summit stalls, Bangkok refinery blast,
  Kyiv hit by missiles, Korea hikes to 3.25%, Gaza, Jazan strike, Kim's
  nuclear tour, Paris students march, Pakistan's man in orbit, Dhaka garment
  unrest, Champions League night, Australia's AI build-out.
- **40 more stories, numbered 16–55** — each with one complete sentence, a
  named source, and a status tag (CONFIRMED / OFFICIAL / REPORTED / CLAIM).
- **World map with numbered pins** for the 15 illustrated stories, **THE DAY
  IN UTC** timeline, and a **DATE CHECK** box listing 14 stories excluded
  because they happened on 23–25 November (the Macy's postponement
  announcement, Cairo tanker fire, Bangladesh wage award, Shenzhou-24
  docking, the Section 301 tariff plan, and more).
- **Honesty footer** — every story happened or was first reported on 26
  November 2026; the pictures are drawn illustrations, not photographs.

## How it is built

`draw.py` draws the whole broadsheet with PIL primitives (no downloaded
images, no network) from the story list in `STORIES.md`, which records the
primary-source publication date for every story. `main.py` (standard library
only) copies the shipped `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`.

## Files

- `main.py` — entrypoint (stdlib only)
- `draw.py` — the broadsheet renderer (PIL)
- `entry.png` — the 1024×1024 image, under 1 MiB
- `STORIES.md` — all 55 stories with sources, tags, and date evidence
- `README.md` — this file
- `LICENSE` — MIT

## Verification

Run the entrypoint twice against fresh copies of this directory (as user
`nobody`); both runs must produce byte-identical `entry.png` files of
1024×1024 pixels and under 1 MiB. See `verify.log`.
