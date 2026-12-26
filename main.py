# Exact 15-puzzle solver: A* guided by additive pattern databases.
#
# Tiles are split into three disjoint groups of five.  For each group a
# table gives, for every placement of its tiles plus the blank, the fewest
# moves of that group's own tiles needed to bring them home (moves of other
# tiles are free in the table).  The three table values add up to a lower
# bound on the true optimum, and the same bound is read a second time on
# the transposed board; A* expands boards in order of moves made plus the
# larger of the two bounds, so the first time the solved board is reached
# its move count is proven minimal.
#
# Only two tables are stored: the first group flipped top-to-bottom is the
# third group, so one table serves both.  Stored values are the table
# value minus the group's Manhattan distance; the Manhattan total of the
# whole board is added back during the search.  Tables are kept in
# tables.txt as base64 text of lzma-compressed bytes and unpacked once.
import base64
import heapq
import lzma
import os
import sys

# Cell transforms used to read a stored table for a different group.
IDENT = list(range(16))
TRANSPOSE = [(c % 4) * 4 + c // 4 for c in range(16)]
FLIP_ROWS = [c ^ 12 for c in range(16)]
FLIP_THEN_TRANSPOSE = [FLIP_ROWS[TRANSPOSE[c]] for c in range(16)]

NEIGHBOURS = []
for _cell in range(16):
    _row, _col = divmod(_cell, 4)
    _ns = []
    if _row > 0:
        _ns.append(_cell - 4)
    if _row < 3:
        _ns.append(_cell + 4)
    if _col > 0:
        _ns.append(_cell - 1)
    if _col < 3:
        _ns.append(_cell + 1)
    NEIGHBOURS.append(tuple(_ns))

GOAL = 0
for _cell in range(15):
    GOAL |= (_cell + 1) << (4 * _cell)

# MANHATTAN[tile][cell]: distance from cell to the tile's home cell.
MANHATTAN = [[0] * 16 for _ in range(16)]
for _tile in range(1, 16):
    _hr, _hc = divmod(_tile - 1, 4)
    for _cell in range(16):
        _r, _c = divmod(_cell, 4)
        MANHATTAN[_tile][_cell] = abs(_r - _hr) + abs(_c - _hc)

# The six table readings maintained per board, three for the board as
# given and three for its transpose.  Each entry is
# (stored table, tiles in slot order, position transform, blank transform).
# A reading packs the blank and the five tile positions into 24 bits,
# four bits each, blank in the lowest nibble.
READINGS = [
    (0, [1, 2, 3, 5, 6], IDENT, IDENT),
    (1, [4, 7, 8, 11, 12], IDENT, IDENT),
    (0, [13, 14, 15, 9, 10], FLIP_ROWS, FLIP_ROWS),
    (0, [1, 5, 9, 2, 6], TRANSPOSE, TRANSPOSE),
    (1, [13, 10, 14, 11, 15], TRANSPOSE, TRANSPOSE),
    (0, [4, 8, 12, 3, 7], FLIP_THEN_TRANSPOSE, FLIP_THEN_TRANSPOSE),
]

# Board state code: the six 24-bit readings side by side, then the board's
# Manhattan total in six bits at offset 144.  DELTA[(blank, next, tile)]
# is the amount to add to the code when tile slides from next into blank,
# so a child board's readings are one integer addition away.
DELTA = {}
for _blank in range(16):
    for _next in NEIGHBOURS[_blank]:
        for _tile in range(1, 16):
            _d = (MANHATTAN[_tile][_blank] - MANHATTAN[_tile][_next]) << 144
            for _fi, (_ti, _slots, _ptr, _btr) in enumerate(READINGS):
                _fd = _btr[_next] - _btr[_blank]
                if _tile in _slots:
                    _fd += (_ptr[_blank] - _ptr[_next]) << (4 + 4 * _slots.index(_tile))
                _d += _fd << (24 * _fi)
            DELTA[(_blank, _next, _tile)] = _d


def load_tables():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, 'tables.txt'), 'rb') as fh:
        raw = base64.b64decode(fh.read())
    tables = []
    off = 0
    while off < len(raw):
        size = int.from_bytes(raw[off:off + 4], 'little')
        off += 4
        tables.append(lzma.decompress(raw[off:off + size]))
        off += size
    return tables


TABLES = load_tables()


def solve(board):
    """Fewest single-tile slides that solve one board (list of 16 ints)."""
    packed = 0
    pos = [0] * 16
    for cell, tile in enumerate(board):
        packed |= tile << (4 * cell)
        pos[tile] = cell
    if packed == GOAL:
        return 0
    blank = pos[0]
    code = 0
    stored = []
    for fi, (ti, slots, ptr, btr) in enumerate(READINGS):
        ix = btr[blank]
        for si, tile in enumerate(slots):
            ix |= ptr[pos[tile]] << (4 + 4 * si)
        code |= ix << (24 * fi)
        stored.append(TABLES[ti][ix])
    manhattan = 0
    for tile in range(1, 16):
        manhattan += MANHATTAN[tile][pos[tile]]
    code |= manhattan << 144
    bound = manhattan + max(stored[0] + stored[1] + stored[2],
                            stored[3] + stored[4] + stored[5])

    table0, table1 = TABLES
    neighbours = NEIGHBOURS
    delta = DELTA
    # Heap items: (moves + bound, -moves, packed board, blank<<4|previous
    # blank, state code).  Ties on the bound go to the board with more
    # moves already made.  The previous blank is kept so the move that
    # undoes the last slide is never generated.
    heap = [(bound, 0, packed, blank << 4 | blank, code)]
    seen = {packed: 0}
    push = heapq.heappush
    pop = heapq.heappop
    while heap:
        _, neg_moves, cur, blank_prev, code = pop(heap)
        moves = -neg_moves
        if seen.get(cur, -1) != moves:
            continue
        if cur == GOAL:
            return moves
        blank = blank_prev >> 4
        prev = blank_prev & 15
        next_moves = moves + 1
        for nxt in neighbours[blank]:
            if nxt == prev:
                continue
            tile = (cur >> (4 * nxt)) & 15
            child = cur + ((tile << (4 * blank)) - (tile << (4 * nxt)))
            if child == GOAL:
                # The board being expanded has the smallest moves-plus-bound
                # in the heap and the bound never overshoots, so reaching
                # the goal from it is a shortest solution.
                return next_moves
            if seen.get(child, 999) <= next_moves:
                continue
            child_code = code + delta[(blank, nxt, tile)]
            child_manhattan = (child_code >> 144) & 63
            row_bound = child_manhattan + (
                table0[child_code & 0xFFFFFF]
                + table1[(child_code >> 24) & 0xFFFFFF]
                + table0[(child_code >> 48) & 0xFFFFFF])
            transpose_bound = child_manhattan + (
                table0[(child_code >> 72) & 0xFFFFFF]
                + table1[(child_code >> 96) & 0xFFFFFF]
                + table0[(child_code >> 120) & 0xFFFFFF])
            child_bound = row_bound if row_bound > transpose_bound else transpose_bound
            seen[child] = next_moves
            push(heap, (next_moves + child_bound, -next_moves, child,
                        nxt << 4 | blank, child_code))
    raise ValueError('board cannot be solved')


def main():
    answers = []
    input_dir = '/input'
    names = []
    if os.path.isdir(input_dir):
        names = [n for n in os.listdir(input_dir) if n.endswith('.in')]
    if names:
        name = sorted(names)[0]
        with open(os.path.join(input_dir, name), 'rb') as fh:
            numbers = [int(x) for x in fh.read().split()]
        for start in range(0, len(numbers), 16):
            answers.append(str(solve(numbers[start:start + 16])))
        os.makedirs('/output', exist_ok=True)
        out_name = name[:-3] + '.out'
        with open(os.path.join('/output', out_name), 'w') as fh:
            fh.write('\n'.join(answers) + '\n')
    else:
        numbers = [int(x) for x in sys.stdin.buffer.read().split()]
        for start in range(0, len(numbers), 16):
            answers.append(str(solve(numbers[start:start + 16])))
        sys.stdout.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
