from typing import List, Dict, Tuple
import random
from src.card import Card, Deck
from src.player import Player
from src.hand import HandEvaluator

class PokerGame:
    def __init__(self, players: List[Player], small_blind: int = 10, big_blind: int = 20):
        self.players = players
        self.small_blind = small_blind
        self.big_blind = big_blind
        self.deck = Deck()
        self.community_cards: List[Card] = []
        self.pot = 0
        self.dealer_index = 0
        self.current_bet = 0
        self.min_raise = 0
        
    def play_hand(self):
        """Plays a single hand of Texas Hold'em"""
        self._reset_hand()
        self._post_blinds()
        self._deal_hole_cards()
        
        # Pre-flop
        print("\n--- Pre-Flop ---")
        self._betting_round()
        if self._check_hand_over(): return
        
        # Flop
        print("\n--- Flop ---")
        self._deal_community_cards(3)
        print(f"Community Cards: {self.community_cards}")
        self._betting_round()
        if self._check_hand_over(): return

        # Turn
        print("\n--- Turn ---")
        self._deal_community_cards(1)
        print(f"Community Cards: {self.community_cards}")
        self._betting_round()
        if self._check_hand_over(): return

        # River
        print("\n--- River ---")
        self._deal_community_cards(1)
        print(f"Community Cards: {self.community_cards}")
        self._betting_round()
        if self._check_hand_over(): return

        # Showdown
        print("\n--- Showdown ---")
        self._showdown()
        
        # Move dealer button
        self.dealer_index = (self.dealer_index + 1) % len(self.players)

    def _reset_hand(self):
        self.deck = Deck()
        self.community_cards = []
        self.pot = 0
        self.current_bet = 0
        self.min_raise = self.big_blind
        for p in self.players:
            p.reset_hand()
            if p.chips == 0:
                p.is_active = False # Should be removed or busted

    def _post_blinds(self):
        num_players = len(self.players)
        sb_idx = (self.dealer_index + 1) % num_players
        bb_idx = (self.dealer_index + 2) % num_players
        
        sb_player = self.players[sb_idx]
        bb_player = self.players[bb_idx]
        
        # Small Blind
        sb_amount = sb_player.bet(self.small_blind)
        self.pot += sb_amount
        print(f"{sb_player.name} posts SB: {sb_amount}")
        
        # Big Blind
        bb_amount = bb_player.bet(self.big_blind)
        self.pot += bb_amount
        self.current_bet = bb_amount
        print(f"{bb_player.name} posts BB: {bb_amount}")

    def _deal_hole_cards(self):
        for _ in range(2):
            for p in self.players:
                if p.is_active:
                    card = self.deck.deal(1)[0]
                    p.hand.append(card)

    def _deal_community_cards(self, n: int):
        self.deck.deal(1) # Burn card
        cards = self.deck.deal(n)
        self.community_cards.extend(cards)

    def _betting_round(self):
        # Start with player left of big blind (pre-flop) or left of dealer (post-flop)
        # Simplified: always start left of dealer, adjust for pre-flop logic if needed
        # Actually standard: 
        # Pre-flop: start at BB + 1 (UTG)
        # Post-flop: start at Dealer + 1 (SB)
        
        active_players = [p for p in self.players if p.is_active and not p.is_all_in]
        if len(active_players) <= 1:
            return

        # Determine starting player index
        start_index = (self.dealer_index + 1) % len(self.players)
        if len(self.community_cards) == 0: # Pre-flop
             start_index = (self.dealer_index + 3) % len(self.players)
        
        current_player_idx = start_index
        players_acted = 0
        num_active_and_allin = len([p for p in self.players if p.is_active])
        
        # We need to loop until everyone has acted and matched the bet
        # Or folded/all-in
        
        # Reset round bets for players (needed to track how much added in this round)
        for p in self.players:
            p.current_round_bet = 0 # Track contribution in THIS betting round separately

        # BUT Player class has `current_bet` which resets?
        # Let's use `p.current_bet` as "bet in this round".
        # At start of betting_round, `current_bet` should be cleared? 
        # No, for pre-flop, blinds are already posted and counted as `current_bet`.
        # For post-flop, everyone starts at 0.
        
        # Actually my `_post_blinds` updates `current_bet`.
        # So for Pre-flop we are good.
        # For Post-flop we need to reset `current_bet` for everyone to 0 before loop?
        if len(self.community_cards) > 0:
            self.current_bet = 0 # No bet yet
            self.min_raise = self.big_blind
            for p in self.players:
                 p.reset_round()

        # The loop continues as long as there are players who haven't matched proper bet
        # AND players still have actions to take.
        
        # Simple approach: Loop through players until all active players verify check.
        # Queue-based or index-based?
        
        # Let's use a simpler "last aggressor" logic
        
        last_raiser_idx = start_index # Initially just the first player
        if len(self.community_cards) == 0:
            last_raiser_idx = (self.dealer_index + 2) % len(self.players) # BB is initial aggressor
        
        players_queue = []
        # Initial fill
        for i in range(len(self.players)):
            idx = (start_index + i) % len(self.players)
            p = self.players[idx]
            if p.is_active and not p.is_all_in:
                players_queue.append(idx)
        
        # If pre-flop, the BB is already "in" for the amount, but needs to act if no one raises?
        # Standard: BB acts last if no raise.
        
        while len(players_queue) > 0:
            idx = players_queue.pop(0)
            player = self.players[idx]
            
            # Check if player still needs to act?
            # If everyone else checks, and we check, done.
            # If someone raised, we generally need to call.
            
            # If only one player left with chips (everyone else folded or all-in), 
            # and that player matches current bet, we are done?
            
            # Actually, just ask the bot for an action
            
            # Prepare Game State
            state = self._get_game_state(player)
            
            if player.bot:
                try:
                    action = player.bot.act(state)
                except Exception as e:
                    print(f"Bot {player.name} error: {e}. Folding.")
                    action = "FOLD"
            else:
                # Should not happen in bot-only game, but for safety
                action = "FOLD"
                
            print(f"{player.name} action: {action}")
            
            # Parse action
            parts = action.split()
            verb = parts[0].upper()
            
            # Calculate amount to call
            to_call = self.current_bet - player.current_bet
            
            if verb == "FOLD":
                player.is_active = False
            elif verb == "CALL":
                amount = player.bet(to_call)
                self.pot += amount
            elif verb == "CHECK":
                if to_call > 0:
                    # Illegal check equals fold? Or force call?
                    # Let's say illegal check -> Fold
                    # Unless it's equal (to_call == 0)
                    print(f"{player.name} cannot CHECK (to_call={to_call}). Folding.")
                    player.is_active = False
                else:
                    # Valid check
                    pass
            elif verb == "RAISE":
                # RAISE [AMOUNT]
                # AMOUNT is usually the total bet (including current bet?) or the increase?
                # Let's assume RAISE to X (Total amount)
                try:
                    raise_to = int(parts[1])
                    if raise_to < self.current_bet + self.min_raise:
                        # Auto-adjust to min raise or all-in?
                        # For simplicity, if invalid, treat as Call (if feasible) or Fold
                        print(f"Invalid Raise amount {raise_to}. Min Total: {self.current_bet + self.min_raise}")
                        # Fallback to call
                        amount = player.bet(to_call)
                        self.pot += amount
                    else:
                        added = raise_to - player.current_bet
                        amount = player.bet(added)
                        self.pot += amount
                        
                        if player.current_bet > self.current_bet:
                            diff = player.current_bet - self.current_bet
                            self.min_raise = diff
                            self.current_bet = player.current_bet
                            
                            # Re-open betting for everyone else
                            # Add all other active players back to queue
                            # (excluding current player)
                            # Simple way: just clear queue and re-fill with others
                            players_queue = []
                            for i in range(1, len(self.players)): # Iterate subsequent players
                                o_idx = (idx + i) % len(self.players)
                                op = self.players[o_idx]
                                if op.is_active and not op.is_all_in:
                                    players_queue.append(o_idx)
                except (IndexError, ValueError):
                    player.is_active = False # Bad format
            elif verb == "ALL-IN":
                 amount = player.bet(player.chips)
                 self.pot += amount
                 if player.current_bet > self.current_bet:
                     diff = player.current_bet - self.current_bet
                     self.min_raise = max(self.min_raise, diff) # Usually min raise doesn't shrink? 
                     self.current_bet = player.current_bet
                     # Re-open betting logic as above
                     players_queue = []
                     for i in range(1, len(self.players)):
                        o_idx = (idx + i) % len(self.players)
                        op = self.players[o_idx]
                        if op.is_active and not op.is_all_in:
                            players_queue.append(o_idx)
            else:
                player.is_active = False # Unknown action

            # Check if everyone folded
            active_count = len([p for p in self.players if p.is_active])
            if active_count == 1:
                return

    def _check_hand_over(self) -> bool:
        active = [p for p in self.players if p.is_active]
        if len(active) == 1:
            winner = active[0]
            print(f"{winner.name} wins {self.pot} (Opponents Folded)")
            winner.chips += self.pot
            return True
        return False

    def _showdown(self):
        active = [p for p in self.players if p.is_active]
        print(f"Showdown Players: {[p.name for p in active]}")
        
        # Evaluate hands
        scored_players = []
        for p in active:
            final_hand = p.hand + self.community_cards
            score = HandEvaluator.evaluate(final_hand)
            scored_players.append((score, p))
            print(f"{p.name} has {score[0]} with high cards {score[1]}")
            
        # Find winner(s)
        scored_players.sort(key=lambda x: x[0], reverse=True)
        best_score = scored_players[0][0]
        winners = [p for score, p in scored_players if score == best_score]
        
        # Split pot
        share = self.pot // len(winners)
        for w in winners:
            w.chips += share
            print(f"{w.name} wins {share} from pot")
            
        # Remainder
        rem = self.pot % len(winners)
        if rem > 0:
            winners[0].chips += rem # Give to first winner (closest to dealer usually, simplified here)
            
    def _get_game_state(self, player: Player) -> dict:
        return {
            'community_cards': [str(c) for c in self.community_cards],
            'pot': self.pot,
            'current_bet': self.current_bet,
            'my_chips': player.chips,
            'my_hand': [str(c) for c in player.hand],
            'to_call': self.current_bet - player.current_bet
        }
