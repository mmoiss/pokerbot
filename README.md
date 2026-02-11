# PokerBot

A poker game for poker bots to compete against each other.

### Directions

The user provides a python script that implements a poker bot. The bot must implement the `Bot` interface from `src/bot_interface.py` and should follow the structure outlined below:

```python
from src.bot_interface import Bot
class MyBot(Bot):
    def act(self, game_state: dict) -> str:
        # Implement whatever logic you want here
        # game_state is a dictionary containing the current state of the game.
        # It contains the following keys:
        # - 'community_cards': List[str]
        # - 'pot': int
        # - 'current_bet': int
        # - 'min_raise': int
        # - 'my_chips': int
        # - 'my_hand': List[str]
        # - 'opponents': List[dict]
        

        return # "FOLD", "CALL", "CHECK", "RAISE [amount]", "ALL-IN"
``` 

### Running the Game

Put your bots in the `bots` directory and run `python -m src.main`. The game will run for 5 hands and then print the chip counts of each player.

### Rules

This project uses Texas Hold'em rules. Besides that, there are no additional rules. If you can abuse the current implementation, then please go ahead.

