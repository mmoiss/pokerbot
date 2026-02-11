# Bots

These bots are just example of what a bot looks like. You can add your own bots to the `bots` directory and they will be loaded automatically. Reference for the implementation: 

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