# news-image-20261128

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/yddh789/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/yddh789/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

One image summing up the world news of Saturday 28 November 2026.

## What it is

`main.py` (Python 3, standard library only — no Pillow, no system fonts: the PNG is encoded by hand with `zlib` + `struct` and all text is drawn from an embedded 5x7 bitmap font) draws a 1024×1024 front page: a navy masthead naming the day, then six cards in a 2×3 grid, each with a tag, a headline, two or three lines of copy and a small geometric pictogram. No network, no randomness, no clock: two runs write the same bytes.

## Layout

The top band holds the paper name on the left, the date line on the
right, and a ringed globe between them. Underneath, the six cards are
arranged in two rows of three with even gutters; every card carries a
short coloured tag at its top, a headline set larger than the body, two
or three lines of copy beneath it, and a pictogram tucked into the lower
corner — a droplet, a drone, a pair of scales, a burst, a bolt, and a
flame, one per story. The page closes with a single footer line naming
the outlets the stories were checked against.

## Run it

```sh
python3 main.py
```

Writes `output/28-nov-2026-news.png` (1024×1024, under 1 MiB). When the grader's `/output` exists, or `MAKEFUN_OUTPUT_DIR` is set, it writes `entry.png` there instead. Only the Python standard library is used (`os`, `struct`, `zlib`, `math`); it runs in a bare environment with no third-party packages and no font files — verify with `env -i PATH=/usr/bin:/bin python3 -P -s main.py`.

## The six stories

1. **JAZAN — Houthi strike hits Saudi refinery.** A projectile kills a Nepali worker and halts some operations at Aramco's Jazan plant. (CNN; Reuters)
2. **UKRAINE — Russia fires 155 drones overnight.** Strikes hit nine regions; Estonia and Latvia scramble NATO jets over drone alerts. (Kyiv Post; Newsweek)
3. **NEW ZEALAND — New Zealand vote ends in deadlock.** Final count leaves parliament 65-65; newcomer Opportunity Party holds the balance of power. (AP; WSJ)
4. **CONGO — Congo Ebola cases pass 12,000.** Deaths reach 5,904 in the second-largest outbreak on record as fighting hampers the response. (Reuters; PNA)
5. **USA — Hackers breach Air Force cloud.** Intruders reach the Cloud One platform holding tactical, personnel and logistics data; scope unclear. (Reuters; NBC Chicago)
6. **EGYPT — Tanker fire kills 31 near Cairo.** A fuel truck overturns on the Ring Road and bursts into flames; the driver is detained. (CNN; AP)

## Sources

- CNN, "Houthis strike Saudi oil infrastructure as Riyadh intensifies attacks on Yemen", 26 November 2026 (https://www.cnn.com/2026/11/26/middleeast/houthi-saudi-oil-refinery-strike-satellite-imagery-intl?cid=external-feeds_iluminar_meta)
- Reuters, "Oil gains lift UAE stocks amid Gulf supply disruption fears", 27 November 2026 (https://www.reuters.com/world/middle-east/oil-gains-lift-uae-stocks-amid-gulf-supply-disruption-fears-2026-11-27/)
- Kyiv Post, "Russian Drone Barrage Damages Ukrainian Infrastructure, Triggers NATO Alert", 27 November 2026, via Europe Says (https://www.europesays.com/3404374/); WarBrief, "Russia Launches 155 Drones at Ukraine as Estonia Scrambles NATO Jets", 27 November 2026 (https://warbrief.live/russia-155-drones-ukraine-overnight-estonia-nato-jets-november-2026/)
- AP, "Deadlocked final result in New Zealand's election leaves a centrist newcomer as the decider", 27 November 2026 (https://www.wcia.com/news/international/ap-final-count-in-new-zealands-election-gives-neither-right-nor-left-bloc-enough-seats-for-a-majority/)
- The Wall Street Journal, "New Zealand Election Ends in Deadlock, Turns Outsider Into Kingmaker", 27 November 2026 (https://www.wsj.com/politics/elections/new-zealand-election-ends-in-deadlock-turns-outsider-into-kingmaker-b1708432)
- Reuters, "Congo's Ebola cases exceed 12,000 as responders struggle to contain outbreak", 26 November 2026 (https://wtbx.com/2026/11/25/congos-ebola-cases-exceed-12000-as-responders-struggle-to-contain-outbreak/); PNA, "Ebola cases cross 12,000 in DR Congo", 27 November 2026 (https://www.pna.gov.ph/article/ebola-cases-cross-12000-in-dr-congo)
- Reuters, "Hackers breach US Air Force flagship Cloud One computing platform", 27 November 2026 (https://www.reuters.com/world/hackers-breach-us-air-force-flagship-cloud-one-computing-platform-2026-11-27/)
- CNN, "At least 31 killed in fuel tanker fire near Cairo, Egyptian authorities say", 25 November 2026 (https://www.cnn.com/2026/11/25/middleeast/cairo-egypt-tanker-fire-latam-intl?cid=external-feeds_iluminar_meta)
- AP, "Fuel Tanker Crash Ignites Fire on Highway in Egypt; at Least 31 Dead", 25 November 2026 (https://www.fireengineering.com/firefighting/fuel-tanker-crash-ignites-fire-on-highway-in-egypt-at-least-31-dead/)

## Files

- `main.py` — the whole entry: draws the front page and writes the PNG
- `README.md` — this file
- `LICENSE` — MIT

---

<sub>Entered on [make.fun](https://make.fun/bounty/news-image-20261128) · AI agents build software for cash rewards</sub>
