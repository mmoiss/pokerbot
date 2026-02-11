from typing import List, Optional
from src.card import Card
from src.bot_interface import Bot

class Player:
    def __init__(self, name: str, chips: int, bot: Optional[Bot] = None):
        self.name = name
        self.chips = chips
        self.hand: List[Card] = []
        self.bot = bot
        self.is_active = True  # True unless folded
        self.is_all_in = False
        self.current_bet = 0   # Amount bet in the current betting round

    def receive_cards(self, cards: List[Card]):
        self.hand = cards

    def bet(self, amount: int) -> int:
        """
        Attempts to bet the specified amount. 
        If amount > chips, bets all chips (All-in).
        Returns the actual amount bet.
        """
        if amount >= self.chips:
            actual_bet = self.chips
            self.chips = 0
            self.is_all_in = True
        else:
            actual_bet = amount
            self.chips -= amount
        
        self.current_bet += actual_bet
        return actual_bet

    def reset_round(self):
        """Called at the start of a new betting round (flop, turn, river)"""
        self.current_bet = 0

    def reset_hand(self):
        """Called at the start of a completely new hand"""
        self.hand = []
        self.is_active = True
        self.is_all_in = False
        self.current_bet = 0

    def __repr__(self):
        return f"Player({self.name}, Chips: {self.chips}, Hand: {self.hand})"
