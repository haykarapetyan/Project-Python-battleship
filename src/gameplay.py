import csv
import random
from src.utils import coord_to_index, index_to_coord, serialize_board, neighbors8, neighbors4, in_bounds, ROWS, COLS


class Board:
    def __init__(self, ships):
        # ships: list of list of (r,c)
        self.ships = [list(s) for s in ships]
        self.cell_state = [['~' for _ in range(10)] for _ in range(10)]
        # mark ships (internal only)
        self.ship_map = [[0 for _ in range(10)] for _ in range(10)]
        for i,ship in enumerate(self.ships):
            for r,c in ship:
                self.ship_map[r][c] = i+1

    def receive_shot(self, r, c):
        if self.cell_state[r][c] in ('M','H'):
            return 'already'
        if self.ship_map[r][c] != 0:
            # hit
            self.cell_state[r][c] = 'H'
            ship_idx = self.ship_map[r][c] - 1
            if self.is_ship_sunk(ship_idx):
                self.mark_surrounding_as_miss(ship_idx)
                return 'sunk'
            return 'hit'
        else:
            self.cell_state[r][c] = 'M'
            return 'miss'

    def is_ship_sunk(self, ship_idx):
        for r,c in self.ships[ship_idx]:
            if self.cell_state[r][c] != 'H':
                return False
        return True

    def mark_surrounding_as_miss(self, ship_idx):
        for r,c in self.ships[ship_idx]:
            for nr,nc in neighbors8(r,c):
                if self.cell_state[nr][nc] == '~':
                    self.cell_state[nr][nc] = 'M'

    def remaining_ships(self):
        return sum(1 for i in range(len(self.ships)) if not self.is_ship_sunk(i))

    def display_for_player(self, reveal_ships=False):
        # reveal_ships true shows ships as 'S'
        lines = []
        header = '  ' + ' '.join([str(c) for c in range(1,11)])
        lines.append(header)
        for i,row in enumerate(self.cell_state):
            display_row = []
            for j,cell in enumerate(row):
                if cell == '~' and reveal_ships and self.ship_map[i][j] != 0:
                    display_row.append('S')
                else:
                    display_row.append(cell)
            lines.append(f"{ROWS[i]} " + ' '.join(display_row))
        return '\n'.join(lines)


class Game:
    def __init__(self, player_ships_file='data/player_ships.csv', bot_ships_file='data/bot_ships.csv', game_state_file='data/game_state.csv'):
        self.player_ships = self.load_ships(player_ships_file)
        self.bot_ships = self.load_ships(bot_ships_file)
        self.player_board = Board(self.player_ships)
        self.bot_board = Board(self.bot_ships)
        self.game_state_file = game_state_file
        self.turn = 0
        # bot targeting state
        self.bot_mode = 'random'  # random, target, axis
        self.bot_targets = []
        self.bot_hits = []  # list of hit cells for current target ship

        # seed game_state file
        with open(self.game_state_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['turn','player_move','player_result','bot_move','bot_result','player_board','bot_board'])

    def load_ships(self, path):
        ships = []
        with open(path, 'r') as f:
            reader = csv.reader(f)
            for row in reader:
                if not row:
                    continue
                coords = row[1]
                parts = [p for p in coords.replace(';',',').split(',') if p]
                ship = [coord_to_index(p) for p in parts]
                ships.append(ship)
        return ships

    def save_state(self, player_move, player_result, bot_move, bot_result):
        with open(self.game_state_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                self.turn,
                f"{index_to_coord(*player_move) if player_move else ''}",
                player_result,
                f"{index_to_coord(*bot_move) if bot_move else ''}",
                bot_result,
                self.player_board.display_for_player(reveal_ships=True),
                self.bot_board.display_for_player(reveal_ships=False)
            ])

    def parse_input_move(self, s):
        s = s.strip().upper()
        try:
            return coord_to_index(s)
        except Exception:
            return None

    def player_turn(self):
        while True:
            mv = input('Your move (e.g. A1): ').strip()
            rc = self.parse_input_move(mv)
            if rc is None:
                print('Invalid coordinate, try again')
                continue
            r,c = rc
            res = self.bot_board.receive_shot(r,c)
            if res == 'already':
                print('You already shot there, try another')
                continue
            return (r,c), res

    def bot_turn(self):
        # choose a cell based on mode
        if self.bot_mode == 'random':
            choices = [(r,c) for r in range(10) for c in range(10) if self.player_board.cell_state[r][c] == '~']
            rc = random.choice(choices)
        elif self.bot_mode == 'target':
            # try from bot_targets list
            while self.bot_targets:
                rc = self.bot_targets.pop(0)
                if self.player_board.cell_state[rc[0]][rc[1]] == '~':
                    break
            else:
                # fallback to random
                self.bot_mode = 'random'
                return self.bot_turn()
        elif self.bot_mode == 'axis':
            # keep searching along axis from hits
            # generate axis candidates
            candidates = []
            if len(self.bot_hits) >= 2:
                r1,c1 = self.bot_hits[0]
                r2,c2 = self.bot_hits[1]
                if r1 == r2:
                    # horizontal
                    row = r1
                    minc = min(c for r,c in self.bot_hits)
                    maxc = max(c for r,c in self.bot_hits)
                    # extend both sides
                    for nc in (minc-1, maxc+1):
                        if in_bounds(row, nc) and self.player_board.cell_state[row][nc] == '~':
                            candidates.append((row,nc))
                else:
                    col = c1
                    minr = min(r for r,c in self.bot_hits)
                    maxr = max(r for r,c in self.bot_hits)
                    for nr in (minr-1, maxr+1):
                        if in_bounds(nr, col) and self.player_board.cell_state[nr][col] == '~':
                            candidates.append((nr,col))
            # if none, fallback to random
            if candidates:
                rc = random.choice(candidates)
            else:
                self.bot_mode = 'random'
                return self.bot_turn()
        else:
            choices = [(r,c) for r in range(10) for c in range(10) if self.player_board.cell_state[r][c] == '~']
            rc = random.choice(choices)

        r,c = rc
        res = self.player_board.receive_shot(r,c)
        # update bot targeting state
        if res == 'hit':
            self.bot_hits.append((r,c))
            if len(self.bot_hits) == 1:
                # add neighbors to targets
                for nr,nc in neighbors4(r,c):
                    if self.player_board.cell_state[nr][nc] == '~':
                        self.bot_targets.append((nr,nc))
                self.bot_mode = 'target'
            elif len(self.bot_hits) == 2:
                # determine axis
                if self.bot_hits[0][0] == self.bot_hits[1][0]:
                    self.bot_mode = 'axis'
                else:
                    self.bot_mode = 'axis'
            else:
                # keep axis
                self.bot_mode = 'axis'
        elif res == 'sunk':
            # clear target state
            self.bot_hits = []
            self.bot_targets = []
            self.bot_mode = 'random'
        return (r,c), res

    def print_boards(self):
        print('\nYour board:')
        print(self.player_board.display_for_player(reveal_ships=True))
        print('\nBot board (known):')
        print(self.bot_board.display_for_player(reveal_ships=False))

    def play(self):
        print('Game start!')
        self.print_boards()
        while True:
            self.turn += 1
            print('\n--- Turn', self.turn, '---')
            # Player phase: player keeps shooting while they hit or sink ships
            while True:
                player_move, player_result = self.player_turn()
                print('You:', index_to_coord(*player_move), player_result)
                # Save state after this player shot (bot_move empty for now)
                self.save_state(player_move, player_result, None, None)

                # Check win immediately after each player shot
                if self.bot_board.remaining_ships() == 0:
                    print('You win!')
                    self.print_boards()
                    return

                # If hit or sunk, player gets another shot; on miss, break to bot phase
                if player_result in ('hit', 'sunk'):
                    if player_result == 'hit':
                        print('Hit! You get another shot.')
                    else:
                        print('Sunk! You get another shot.')
                    continue
                else:
                    break

            # Bot phase: bot keeps shooting while it hits or sinks ships
            while True:
                bot_move, bot_result = self.bot_turn()
                print('Bot:', index_to_coord(*bot_move), bot_result)
                # Save state after this bot shot (player_move empty for these rows)
                self.save_state(None, None, bot_move, bot_result)

                # Check win after each bot shot
                if self.player_board.remaining_ships() == 0:
                    print('Bot wins!')
                    self.print_boards()
                    return

                if bot_result in ('hit', 'sunk'):
                    if bot_result == 'hit':
                        print('Bot scored a hit and will shoot again.')
                    else:
                        print('Bot sunk a ship and will shoot again.')
                    continue
                else:
                    break

            # End of turn: print both boards
            self.print_boards()
