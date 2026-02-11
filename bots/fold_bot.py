from src.bot_interface import Bot

class FoldBot(Bot):
    def act(self, game_state: dict) -> str:
        return "FOLD"