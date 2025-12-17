from src.ship_input import get_player_ships
from src.bot_generation import generate_bot_ships
from src.gameplay import Game
import os

os.makedirs('data', exist_ok=True)
os.makedirs('outputs', exist_ok=True)

PLAYER_FILE = 'data/player_ships.csv'
BOT_FILE = 'data/bot_ships.csv'
GAME_STATE = 'data/game_state.csv'


def main():
    print('Welcome to Simplified Battleship!')
    # Get player ships (prompts user)
    player_ships = get_player_ships(PLAYER_FILE)

    # Generate bot ships
    bot_ships = generate_bot_ships(BOT_FILE)

    # Start gameplay
    game = Game(player_ships_file=PLAYER_FILE, bot_ships_file=BOT_FILE, game_state_file=GAME_STATE)
    game.play()


if __name__ == '__main__':
    main()
