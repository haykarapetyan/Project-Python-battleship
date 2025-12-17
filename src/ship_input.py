import csv
from src.utils import coord_to_index, index_to_coord, neighbors8, in_bounds, ROWS, COLS, ship_cells_from_coords

SHIP_SIZES = [4,3,3,2,2,2,1,1,1,1]


def save_ships_to_csv(ships, path):
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        for ship in ships:
            size = len(ship)
            coords = ';'.join([index_to_coord(r,c) for r,c in ship])
            writer.writerow([size, coords])


def parse_coord_list(s: str):
    parts = [p.strip().upper() for p in s.split(',') if p.strip()]
    res = []
    for p in parts:
        res.append(p)
    return res


def validate_ships(ships):
    # ships: list of list of (r,c)
    # check sizes
    sizes = sorted([len(s) for s in ships], reverse=True)
    if sizes != sorted(SHIP_SIZES, reverse=True):
        return False, f'Invalid ship sizes: found {sorted([len(s) for s in ships])}'

    occupied = set()
    for ship in ships:
        # check contiguous line
        if len(ship) == 1:
            r,c = ship[0]
            if not in_bounds(r,c):
                return False, 'Ship out of bounds'
        else:
            rows = [r for r,c in ship]
            cols = [c for r,c in ship]
            if not (all(r==rows[0] for r in rows) or all(c==cols[0] for c in cols)):
                return False, 'Ship must be straight line'
            # contiguous
            if all(r==rows[0] for r in rows):
                sorted_cols = sorted(cols)
                if sorted_cols != list(range(sorted_cols[0], sorted_cols[0]+len(cols))):
                    return False, 'Ship cells must be contiguous'
            else:
                sorted_rows = sorted(rows)
                if sorted_rows != list(range(sorted_rows[0], sorted_rows[0]+len(rows))):
                    return False, 'Ship cells must be contiguous'
        # bounds & adjacency
        for r,c in ship:
            if not in_bounds(r,c):
                return False, 'Ship out of bounds'
            # check neighbors for other ships
            for nr,nc in neighbors8(r,c):
                if (nr,nc) in occupied:
                    return False, 'Ships touch each other'
        for cell in ship:
            occupied.add(cell)
    return True, ''


def get_player_ships(save_path='data/player_ships.csv'):
    print('Enter your ships. Use coordinates like A1 or J10. For multi-cell ships provide comma-separated cells in order, e.g. A1,A2,A3,A4')
    ships = []
    for expected in SHIP_SIZES:
        while True:
            s = input(f'Enter ship of size {expected}: ').strip()
            try:
                coords = parse_coord_list(s)
                if len(coords) != expected:
                    print(f'You entered {len(coords)} cells, expected {expected}. Try again.')
                    continue
                cells = ship_cells_from_coords(coords)
            except Exception as e:
                print('Invalid input, try again. Example: A1,A2,A3')
                continue
            ships.append(cells)
            break

    ok, msg = validate_ships(ships)
    if not ok:
        print('Validation failed:', msg)
        print('Please restart and enter ships again.')
        raise SystemExit(1)

    save_ships_to_csv(ships, save_path)
    print(f'Player ships saved to {save_path}')
    return ships


if __name__ == '__main__':
    get_player_ships()
