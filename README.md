### PokerBot

A poker game for poker bots to compete against each other.

## Directions

The user provides a python script that implements a poker bot. The bot must implement the `Bot` interface from `src/bot_interface.py` and should follow the structure outlined below:

```python
from src.bot_interface import Bot
class MyBot(Bot):
    def act(self, game_state: dict) -> str:
        # Inspect game_state
        hand = game_state['my_hand']
        curr_bet = game_state['current_bet']
        
        # Decide action
        if curr_bet > 100:
            return "FOLD"
        return "CALL"
``` 

## Rules

This project uses Texas Hold'em rules. Besides that, there are no additional rules. If you can abuse the current implementation, then please go ahead.

