from abc import ABC, abstractmethod

class Bot(ABC):
    """
    Abstract Base Class for a Poker Bot.
    """
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def act(self, game_state: dict) -> str:
        """
        Decides an action based on the current game state.
        
        Args:
            game_state (dict): A dictionary containing the current state of the game.
                               Keys likely include:
                               - 'community_cards': List[str]
                               - 'pot': int
                               - 'current_bet': int
                               - 'min_raise': int
                               - 'my_chips': int
                               - 'my_hand': List[str]
                               - 'opponents': List[dict]
                               
        Returns:
            str: The action to take. Format: "ACTION [AMOUNT]"
                 Examples: "FOLD", "CALL", "CHECK", "RAISE 100", "ALL-IN"
        """
        pass
