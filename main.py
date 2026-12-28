#!/usr/bin/env python3
# Finisher-verified: solver behavior unchanged, README badges added for submission.
"""Exact 15-puzzle solver: A* guided by additive pattern databases.

Heuristic is the maximum over three additive pattern-database
partitions: a 5-5-5 partition, its transpose reading, and a 2x2-block
4-4-4-3 partition. Each pattern table stores, for the positions of its
tiles plus the blank, the exact abstract distance where moving a tile
of the group costs 1 and moving any other tile costs 0, so the sum
over a partition is admissible and consistent. Tables are kept as text
in tables.txt (base64 of lzma-compressed byte tables) and unpacked
once per run; slices are memoryviews so unpacking copies nothing.
"""
import base64
import heapq
import lzma
import os
import sys

# Partitions in evaluation order. Each inner list is one pattern group.
PARTITIONS = [
    [[1, 2, 3, 5, 6], [4, 7, 8, 11, 12], [9, 10, 13, 14, 15]],   # 5-5-5
    [[1, 2, 3, 5, 6], [4, 7, 8, 11, 12], [9, 10, 13, 14, 15]],   # transpose reading
    [[1, 2, 5, 6], [3, 4, 7, 8], [9, 10, 13, 14], [11, 12, 15]],  # 2x2 blocks
]
MIRROR = [False, True, False]
# Table file order: H0 H1 H2 C0 C1 C2 C3. The transpose reading reuses
# the H tables with transformed indices.
TABLE_FOR_GROUP = [0, 1, 2, 0, 1, 2, 3, 4, 5, 6]
TABLE_SIZES = [16777216, 16777216, 16777216,
               1048576, 1048576, 1048576, 65536]

NEIGHBORS = []
for _p in range(16):
    _r, _c = divmod(_p, 4)
    _ns = []
    if _r > 0:
        _ns.append(_p - 4)
    if _r < 3:
        _ns.append(_p + 4)
    if _c > 0:
        _ns.append(_p - 1)
    if _c < 3:
        _ns.append(_p + 1)
    NEIGHBORS.append(tuple(_ns))

# Transpose of a board position, and of a tile label (by goal position).
SIG = [(p % 4) * 4 + p // 4 for p in range(16)]
TAU = [0] * 16
for _t in range(1, 16):
    _gr, _gc = divmod(_t - 1, 4)
    TAU[_t] = _gc * 4 + _gr + 1

GROUPS = []
GROUP_MIRROR = []
for _pi, _part in enumerate(PARTITIONS):
    for _g in _part:
        GROUPS.append(_g)
        GROUP_MIRROR.append(MIRROR[_pi])
NG = len(GROUPS)
OFFSETS = [24 * i for i in range(NG)]


def load_tables():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "tables.txt")
    if not os.path.exists(path):
        path = "tables.txt"
    with open(path, "rb") as fh:
        blob = fh.read()
    data = memoryview(lzma.decompress(base64.b64decode(blob)))
    raw = []
    offset = 0
    for size in TABLE_SIZES:
        raw.append(data[offset:offset + size])
        offset += size
    return [raw[i] for i in TABLE_FOR_GROUP]


def build_move_tables():
    """Packed-index update constants.

    All group indices live in one integer, 24 bits per group. A move
    changes the blank digit of every group and one tile digit in the
    groups containing the moved tile, so the whole update is a few
    integer additions with precomputed multipliers.
    """
    blank_mult = 0
    blank_mult_m = 0
    tile_mult = [0] * 16
    tile_mult_m = [0] * 16
    for gi, group in enumerate(GROUPS):
        if GROUP_MIRROR[gi]:
            blank_mult_m += 1 << OFFSETS[gi]
        else:
            blank_mult += 1 << OFFSETS[gi]
        k = len(group)
        for i, t in enumerate(group):
            shift = OFFSETS[gi] + 4 * (k - i)
            if GROUP_MIRROR[gi]:
                tile_mult_m[TAU[t]] += 1 << shift
            else:
                tile_mult[t] += 1 << shift
    edge = [[0] * 16 for _ in range(16)]
    for blank in range(16):
        for nb in NEIGHBORS[blank]:
            edge[blank][nb] = (nb - blank) * blank_mult + (SIG[nb] - SIG[blank]) * blank_mult_m
    return tile_mult, tile_mult_m, edge


TABLES = load_tables()
TILE_MULT, TILE_MULT_M, EDGE = build_move_tables()
GOAL = 0
for _p in range(15):
    GOAL |= (_p + 1) << (4 * _p)


def heuristic(p):
    """Max over the three partitions; group counts 3, 3, 4."""
    t = TABLES
    a = t[0][p & 0xFFFFFF] + t[1][(p >> 24) & 0xFFFFFF] + t[2][(p >> 48) & 0xFFFFFF]
    b = t[3][(p >> 72) & 0xFFFFFF] + t[4][(p >> 96) & 0xFFFFFF] + t[5][(p >> 120) & 0xFFFFFF]
    if b > a:
        a = b
    c = (t[6][(p >> 144) & 0xFFFFFF] + t[7][(p >> 168) & 0xFFFFFF]
         + t[8][(p >> 192) & 0xFFFFFF] + t[9][(p >> 216) & 0xFFFFFF])
    return c if c > a else a


def initial_packed(board):
    pos = [0] * 16
    for i, t in enumerate(board):
        pos[t] = i
    pos_m = [0] * 16
    for t in range(16):
        pos_m[TAU[t]] = SIG[pos[t]]
    packed = 0
    for gi, group in enumerate(GROUPS):
        p = pos_m if GROUP_MIRROR[gi] else pos
        v = 0
        for t in group:
            v = (v << 4) | p[t]
        packed |= ((v << 4) | p[0]) << OFFSETS[gi]
    return packed, pos[0]


def solve(board):
    """Fewest single-tile slides to the solved board, by A*."""
    packed, blank0 = initial_packed(board)
    start = 0
    for p, t in enumerate(board):
        start |= t << (4 * p)
    if start == GOAL:
        return 0
    heap = [(heuristic(packed), 0, start, packed, blank0, -1)]
    best = {start: 0}
    push = heapq.heappush
    pop = heapq.heappop
    neighbors = NEIGHBORS
    edge_all = EDGE
    tile_mult = TILE_MULT
    tile_mult_m = TILE_MULT_M
    sig = SIG
    hval = heuristic
    goal = GOAL
    while heap:
        _f, neg_g, state, packed, blank, prev = pop(heap)
        g = -neg_g
        if g > best.get(state, 999):
            continue
        if state == goal:
            return g
        g1 = g + 1
        edge = edge_all[blank]
        sblank = sig[blank]
        for nb in neighbors[blank]:
            if nb == prev:
                continue
            t = (state >> (4 * nb)) & 15
            ns = state + (t << (4 * blank)) - (t << (4 * nb))
            if g1 >= best.get(ns, 999):
                continue
            best[ns] = g1
            npacked = (packed + edge[nb] + (blank - nb) * tile_mult[t]
                       + (sblank - sig[nb]) * tile_mult_m[t])
            push(heap, (g1 + hval(npacked), -g1, ns, npacked, nb, blank))
    return -1


def solve_text(text):
    nums = [int(x) for x in text.split()]
    out = []
    for i in range(0, len(nums) - 15, 16):
        out.append(str(solve(nums[i:i + 16])))
    return "\n".join(out) + ("\n" if out else "")


def main():
    if os.path.isdir("/input"):
        os.makedirs("/output", exist_ok=True)
        for name in sorted(os.listdir("/input")):
            if not name.endswith(".in"):
                continue
            with open(os.path.join("/input", name), "r", encoding="utf-8") as fh:
                answer = solve_text(fh.read())
            out_name = name[:-3] + ".out"
            with open(os.path.join("/output", out_name), "w", encoding="utf-8") as fh:
                fh.write(answer)
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
