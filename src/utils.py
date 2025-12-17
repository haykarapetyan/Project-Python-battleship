import string
from typing import Tuple, List, Set

ROWS = list(string.ascii_uppercase[:10])
COLS = list(range(1, 11))


def coord_to_index(coord: str) -> Tuple[int, int]:
    coord = coord.strip().upper()
    if len(coord) < 2:
        raise ValueError('Invalid coord')
    row = coord[0]
    col = int(coord[1:])
    r = ROWS.index(row)
    c = COLS.index(col)
    return r, c


def index_to_coord(r: int, c: int) -> str:
    return f"{ROWS[r]}{COLS[c]}"


def in_bounds(r: int, c: int) -> bool:
    return 0 <= r < 10 and 0 <= c < 10


def neighbors8(r: int, c: int) -> List[Tuple[int, int]]:
    res = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            rr = r + dr
            cc = c + dc
            if in_bounds(rr, cc):
                res.append((rr, cc))
    return res


def neighbors4(r: int, c: int) -> List[Tuple[int, int]]:
    res = []
    for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):
        rr = r + dr
        cc = c + dc
        if in_bounds(rr, cc):
            res.append((rr, cc))
    return res


def ship_cells_from_coords(coords: List[str]) -> List[Tuple[int,int]]:
    return [coord_to_index(c) for c in coords]


def serialize_board(board: List[List[str]]) -> str:
    # join rows with | and cells with '' for compact CSV storage
    return '\\n'.join([''.join(row) for row in board])


def deserialize_board(text: str) -> List[List[str]]:
    rows = text.split('\\n')
    return [list(r) for r in rows]
