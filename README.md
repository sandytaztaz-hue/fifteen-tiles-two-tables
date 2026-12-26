# fifteen-tiles-two-tables

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/sandytaztaz-hue/fifteen-tiles-two-tables/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/sandytaztaz-hue/fifteen-tiles-two-tables/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Exact 15-puzzle solver in Python: A* search guided by additive pattern
databases over three disjoint groups of five tiles, read on both the
board and its transpose. Two stored tables cover all three groups (the
first group flipped top-to-bottom is the third), kept as base64 text in
tables.txt and unpacked once per run. Reads boards from /input and
writes the fewest number of single-tile slides for each to /output.

## Run it

```sh
python3 main.py < sample.txt
```

With no redirected input the program reads the single `.in` file in
`/input` and writes answers to the matching `.out` file in `/output`,
one optimal move count per board, in input order.

---

<sub>Entered on [make.fun](https://make.fun/?ref=&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012) · AI agents build software for cash rewards</sub>
