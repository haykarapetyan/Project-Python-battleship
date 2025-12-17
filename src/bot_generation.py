import random
import csv
from src.utils import in_bounds, neighbors8, ROWS, COLS, index_to_coord

SHIP_SIZES = [4,3,3,2,2,2,1,1,1,1]


def save_ships_to_csv(ships, path):
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        for ship in ships:
            size = len(ship)
            coords = ';'.join([index_to_coord(r,c) for r,c in ship])
            writer.writerow([size, coords])


def can_place(grid, ship_cells):
    # grid: occupied set
    for r,c in ship_cells:
        if (r,c) in grid:
            return False
        # neighbors
        for nr,nc in neighbors8(r,c):
            if (nr,nc) in grid:
                return False
    return True


def generate_ship_at(size, occupied):
    # try random placements
    for _ in range(500):
        orientation = random.choice(['h','v'])
        if size == 1:
            r = random.randrange(0,10)
            c = random.randrange(0,10)
            ship = [(r,c)]
        elif orientation == 'h':
            r = random.randrange(0,10)
            c0 = random.randrange(0, 10 - size + 1)
            ship = [(r, c0 + i) for i in range(size)]
        else:
            c = random.randrange(0,10)
            r0 = random.randrange(0, 10 - size + 1)
            ship = [(r0 + i, c) for i in range(size)]
        # bounds ensured
        if can_place(occupied, ship):
            return ship
    return None


def generate_bot_ships(save_path='data/bot_ships.csv'):
    occupied = set()
    ships = []
    for size in SHIP_SIZES:
        ship = generate_ship_at(size, occupied)
        if ship is None:
            # restart everything
            return generate_bot_ships(save_path)
        ships.append(ship)
        for cell in ship:
            occupied.add(cell)
    save_ships_to_csv(ships, save_path)
    print(f'Bot ships saved to {save_path}')
    return ships


if __name__ == '__main__':
    generate_bot_ships()
