[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/karmilanerila/makefun-sliding-15-puzzle-blitz-0533.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/karmilanerila/makefun-sliding-15-puzzle-blitz-0533/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/karmilanerila/makefun-sliding-15-puzzle-blitz-0533/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

# Sliding 15-Puzzle Blitz solver

Exact solver for the 4x4 sliding 15-puzzle: reads boards from
`/input/<id>.in` (or stdin), writes the minimum number of single-tile
slides for each board to `/output/<id>.out` (or stdout).

Method: A* search guided by the maximum of three additive
pattern-database partitions (5-5-5, its transpose reading, and 2x2
blocks 4-4-4-3). Each pattern table stores exact abstract distances
where moving a group tile costs 1 and any other tile costs 0, so each
partition sum is admissible and consistent and the first goal popped
is optimal. Tables are text in `tables.txt` (base64 of
lzma-compressed byte tables), unpacked once per run as memoryview
slices.

Run: `python3 main.py < sample.txt`
