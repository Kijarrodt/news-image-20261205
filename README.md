# Saturday 5 December 2026 — dense world front page

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Kijarrodt/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Kijarrodt/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

A dense newspaper front page summing up the world news of Saturday
5 December 2026 in one 1024×1024 image: 26 stories (3 leads, 8 cards,
15 briefs), a world map with 12 pins, a day-in-numbers panel and a
sources footer. Every illustration is drawn in code with Pillow — no
photographs.

Lead stories: Ukraine's all-day power cuts after grid strikes, the
Gambia voting as Barrow seeks a third term, and Fort Hood's first
military execution since 1961.

## Run

```sh
python3 render_front.py   # draws entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies entry.png to out/
```

`main.py` is the entrypoint: it copies the repository's `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png`, so both runs write identical bytes.

## Data

Stories, facts and attributions come from the make.fun news edition of
2026-12-05 (via the `news/editions` API, provisional at build time):
26 stories across 7 regions. See RESEARCH.md for the full fact list.
