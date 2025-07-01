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
