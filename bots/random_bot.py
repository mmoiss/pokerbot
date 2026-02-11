import random
from src.bot_interface import Bot

class RandomBot(Bot):
    def act(self, game_state: dict) -> str:
        # Simple random bot
        actions = ["FOLD", "CALL", "CHECK", "RAISE", "ALL-IN"]
        action = random.choice(actions)
        
        if action == "RAISE":
            # Determine a random amount to raise
            current_bet = game_state['current_bet']
            my_chips = game_state['my_chips']
            min_raise = game_state.get('min_raise', 10) # Default if not provided
            
            if my_chips > current_bet + min_raise:
                amount = random.randint(current_bet + min_raise, my_chips)
                return f"RAISE {amount}"
            else:
                return "CALL" # Fallback if not enough to raise
        
        return action
