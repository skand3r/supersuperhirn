from src.supersuperhirn.network import IHTTPClient
from src.supersuperhirn.network.Move import Move


class RemoteRater:
    def __init__(self, client: IHTTPClient, gamerid: str):
        self.client = client
        self.gamerid = gamerid

    def code_raten(self, gameid: int, positions: int, colors: int, value: str) -> Move:
        """
        Sends a guess to the server and returns the feedback as Move.

        :param gameid: ID of the current game (0 for new game)
        :param positions: Number of positions in the code (e.g. 4)
        :param colors: Number of different possible colors (e.g. 6)
        :param value: The guessed code as a comma-separated string, e.g. "1,3,4,2"
        :return: Feedback from the server as a string, e.g. "7,8"
        """
        move = Move(
            gameid=gameid,
            gamerid=self.gamerid,
            positions=positions,
            colors=colors,
            value=value
        )

        response = self.client.sende_anfrage(move)
        feedback_move = self.client.empfange_antwort(response)

        return feedback_move

    def start_game(self, positions: int, colors: int) -> Move:
        """
        Starts a new game on the server and returns the initial game state as Move.

        :param positions: Number of positions the pattern to be guessed will have.
        :param colors: Maximum number of different colors in the pattern.
        :return: The initial Move object from the server, containing the new gameid.
        """
        # gameid 0 bedeutet, ein neues Spiel zu starten
        # value ist ein leerer String bei Spielstart
        initial_move = Move(
            gameid=0,  # Start a new game
            gamerid=self.gamerid,
            positions=positions,
            colors=colors,
            value=""  # Empty string at game start
        )

        response = self.client.sende_anfrage(initial_move)
        # The answered Move object, containing the new gameid
        game_start_feedback = self.client.empfange_antwort(response)

        return game_start_feedback




