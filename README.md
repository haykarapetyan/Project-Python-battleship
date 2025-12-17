# Simplified Battleship (Terminal)

Run `python main.py` after installing requirements.

Overview:
- Player places ships via simple terminal prompts.
- Bot generates a valid random layout.
- Game plays turn-by-turn with CSV logging in `data/game_state.csv`.
- Ships cannot touch each other (even diagonally).

CSV ship format (`data/player_ships.csv` and `data/bot_ships.csv`):
- Each line: size,coord1;coord2;...
- Example: `4,A1;A2;A3;A4`

Board coordinates: rows A-J and columns 1-10 (e.g., `A1`, `J10`).

Requirements:
- Python 3.8+

To run:
```powershell
pip install -r requirements.txt
python main.py
```

Files of interest:
- `main.py` — entry point
- `src/ship_input.py` — player ship entry & validation
- `src/bot_generation.py` — bot layout generation
- `src/gameplay.py` — game loop and CSV tracking
- `src/utils.py` — helpers

This is a straightforward, readable implementation intended to be easy to follow and extend.
