import os
import sys
import importlib.util
import inspect
from src.bot_interface import Bot
from src.player import Player
from src.game import PokerGame
    
def load_bots(bots_dir: str) -> list:
    bots = []
    if not os.path.exists(bots_dir):
        print(f"Bots directory {bots_dir} not found.")
        return bots
        
    for filename in os.listdir(bots_dir):
        if filename.endswith(".py") and filename != "__init__.py":
            filepath = os.path.join(bots_dir, filename)
            module_name = filename[:-3]
            
            spec = importlib.util.spec_from_file_location(module_name, filepath)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = module
                spec.loader.exec_module(module)
                
                # Find Bot subclasses
                for name, obj in inspect.getmembers(module):
                    if inspect.isclass(obj) and issubclass(obj, Bot) and obj is not Bot:
                        try:
                            # Instantiate bot
                            bot_instance = obj(name=name)
                            bots.append(bot_instance)
                            print(f"Loaded bot: {name} from {filename}")
                        except Exception as e:
                            print(f"Failed to instantiate {name}: {e}")
    return bots

def main():
    # Setup paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(base_dir) # up one level from src
    bots_dir = os.path.join(project_root, 'bots')
    
    print(f"Loading bots from {bots_dir}...")
    bots = load_bots(bots_dir)
    
    if len(bots) < 2:
        print("Not enough bots to play (need at least 2).")
        # Add some default bots if none found?
        # No, user should provide them.
        return

    # Create Players
    players = []
    starting_chips = 1000
    for bot in bots:
        players.append(Player(name=bot.name, chips=starting_chips, bot=bot))
        
    print(f"Starting game with {len(players)} players.")
    
    game = PokerGame(players)
    
    # Run a few hands
    for i in range(5):
        print(f"\n=== Hand {i+1} ===")
        # Remove busted players
        game.players = [p for p in game.players if p.chips > 0]
        if len(game.players) < 2:
            print("Game Over! Winner: " + game.players[0].name)
            break
            
        game.play_hand()
        
        print("\nChip Counts:")
        for p in game.players:
            print(f"{p.name}: {p.chips}")

if __name__ == "__main__":
    main()
