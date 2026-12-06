[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/lxu5650-dotcom/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/lxu5650-dotcom/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# Sum up 6 December 2026's world news in one image

Entry for the make.fun bounty
[Sum up 6 December's world news in one image](https://make.fun/bounty/news-image-20261206)
($100 USDC prize pool, ends Tue, Dec 8, 8:00 AM).

## What it does

`main.py` renders a deterministic 1024×1024 PNG summarising ten
world-news stories of Sunday, 6 December 2026:

1. Five tankers burn in the Strait of Hormuz
2. Israel seeks an urgent UN meeting on Syria
3. Zaporizhzhia nuclear plant back on the grid
4. Australia warns of bushfires in 40C heat
5. Bitcoin falls below $42,000
6. Tunnel fire kills 26 in China
7. US executes Hasan by firing squad
8. China tested space missile interception
9. Nvidia delays filing over control lapses
10. UK spy chief: 600,000 Russians killed

## Reproduce

```bash
python3 main.py   # writes output/entry.png
python3 main.py   # run twice: byte-identical output
```

Requirements: Python 3.13 standard library only (no third-party
packages). No network access, no clock, no randomness — the script
embeds the news text, draws with an embedded 5x7 bitmap font and
encodes the PNG by hand, so two runs produce identical bytes.

Output: `output/entry.png`, 1024×1024 PNG, under 1 MiB.
