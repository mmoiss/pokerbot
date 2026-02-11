from collections import Counter
from typing import List, Tuple
from src.card import Card

class HandEvaluator:
    RANK_HIGH_CARD = 0
    RANK_ONE_PAIR = 1
    RANK_TWO_PAIR = 2
    RANK_THREE_OF_A_KIND = 3
    RANK_STRAIGHT = 4
    RANK_FLUSH = 5
    RANK_FULL_HOUSE = 6
    RANK_FOUR_OF_A_KIND = 7
    RANK_STRAIGHT_FLUSH = 8

    @staticmethod
    def evaluate(cards: List[Card]) -> Tuple[int, List[int]]:
        """
        Evaluates the best 5-card hand from the given list of cards (must be at least 5).
        Returns a tuple (rank_category, sorted_card_values_descending) for comparison.
        """
        if len(cards) < 5:
            raise ValueError("Need at least 5 cards to evaluate a hand")

        # Sort cards by rank descending
        # We need numeric values for ranks to sort and check sequences
        # Card.value property gives 2-14 (2-Ace)
        
        # We need to check all combinations of 5 cards? 
        # Actually for 7 cards (Hold'em), checking all 21 combinations of 5 is easy.
        import itertools
        best_hand_score = (-1, [])

        for hand_combo in itertools.combinations(cards, 5):
            score = HandEvaluator._score_5_cards(list(hand_combo))
            if score > best_hand_score:
                best_hand_score = score
        
        return best_hand_score

    @staticmethod
    def _score_5_cards(cards: List[Card]) -> Tuple[int, List[int]]:
        # Sort by value descending
        cards.sort(key=lambda c: c.value, reverse=True)
        values = [c.value for c in cards]
        suits = [c.suit for c in cards]
        
        is_flush = len(set(suits)) == 1
        
        # Check straight
        # distinct values
        distinct_values = sorted(list(set(values)), reverse=True)
        is_straight = False
        straight_high = -1
        
        # Simple straight check for 5 cards: 
        # calculated values are already desc sorted. 
        # checks if values are consecutive
        if len(distinct_values) == 5:
            if values[0] - values[4] == 4:
                is_straight = True
                straight_high = values[0]
            # Wheel check: A, 5, 4, 3, 2 -> 14, 5, 4, 3, 2
            elif values == [14, 5, 4, 3, 2]:
                is_straight = True
                straight_high = 5 # 5-high straight
                # adjust values for comparison: 5, 4, 3, 2, 1
                values = [5, 4, 3, 2, 1] 

        if is_straight and is_flush:
            return (HandEvaluator.RANK_STRAIGHT_FLUSH, values)
        
        if len(set(values)) == 2:
            # Four of a kind or Full House
            # 4+1 or 3+2
            counts = Counter(values)
            if 4 in counts.values():
                # Four of a kind
                quad_val = [k for k,v in counts.items() if v == 4][0]
                kicker = [k for k,v in counts.items() if v == 1][0]
                return (HandEvaluator.RANK_FOUR_OF_A_KIND, [quad_val, kicker])
            else:
                # Full House
                trip_val = [k for k,v in counts.items() if v == 3][0]
                pair_val = [k for k,v in counts.items() if v == 2][0]
                return (HandEvaluator.RANK_FULL_HOUSE, [trip_val, pair_val])
        
        if is_flush:
            return (HandEvaluator.RANK_FLUSH, values)
            
        if is_straight:
            return (HandEvaluator.RANK_STRAIGHT, [straight_high])
            
        if len(set(values)) == 3:
            # Three of a kind or Two Pair
            # 3+1+1 or 2+2+1
            counts = Counter(values)
            if 3 in counts.values():
                 # Three of a kind
                trip_val = [k for k,v in counts.items() if v == 3][0]
                kickers = sorted([k for k,v in counts.items() if v == 1], reverse=True)
                return (HandEvaluator.RANK_THREE_OF_A_KIND, [trip_val] + kickers)
            else:
                # Two Pair
                pairs = sorted([k for k,v in counts.items() if v == 2], reverse=True)
                kicker = [k for k,v in counts.items() if v == 1][0]
                return (HandEvaluator.RANK_TWO_PAIR, pairs + [kicker])
                
        if len(set(values)) == 4:
            # One Pair
            counts = Counter(values)
            pair_val = [k for k,v in counts.items() if v == 2][0]
            kickers = sorted([k for k,v in counts.items() if v == 1], reverse=True)
            return (HandEvaluator.RANK_ONE_PAIR, [pair_val] + kickers)
            
        return (HandEvaluator.RANK_HIGH_CARD, values)
