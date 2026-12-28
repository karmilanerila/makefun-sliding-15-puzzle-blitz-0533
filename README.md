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
