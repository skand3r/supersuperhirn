import json

"""
    Represents a Move for SuperSuperHirn online mode.
    :param gameid: (int) The Game ID.
        - 0 means: start a new Game
        - antoher number identifies a certain Game on the Server
        
    :param gamerid (str) The Gamer ID.
        - the Player is able to choose it freely (e.g. "Player123")
        
    :param positions: (int) Number of Positions the pattern to be guessed have
        - needs to be (>=1, <=9)
        - selectable at the beginning of the game
        
    :param colors: (int) Maximum numer of different Colors in the pattern
        - needs to be (>=1, <=8)
        - selectable at the beginning of the game
        
    :param value: (str) Value of the attempt to be evaluated or the evaluation
        - either the attempt to be evaluated (request to the server)
        - or the evaluation (response from the server)
        - empty String at game start
"""

class Move:
    def __init__(self, gameid, gamerid, positions, colors, value):
            self.gameid = gameid        # ID of a certain Game
            self.gamerid = gamerid      # ID of the Gamer
            self.positions = positions  # Numer of Positions the pattern to be guessed have
            self.colors = colors        # Maximum numer of different Colors in the pattern
            self.value = value          # Value of the attempt or the evaluation

    # Serialize Move to JSON
    def to_json(self) -> str:
        return json.dumps({
            "gameid": self.gameid,
            "gamerid": self.gamerid,
            "positions": self.positions,
            "colors": self.colors,
            "value": self.value
        })

    # Deserialize JSON to Move
    def from_json(json_str: str) -> 'Move':
        data = json.loads(json_str)
        return Move(
            gameid=data["gameid"],
            gamerid=data["gamerid"],
            positions=data["positions"],
            colors=data["colors"],
            value=data["value"]
        )
