from src.bot_interface import Bot

class CallerBot(Bot):
    def act(self, game_state: dict) -> str:
        return "CALL"
