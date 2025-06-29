import itertools
import random
from typing import List

from supersuperhirn.src.Model.Ergebnis import Ergebnis
from supersuperhirn.src.Model.Farbe import Farbe
from supersuperhirn.src.Strategy.RaterStrategie import RaterStrategie


class KiRaterStrategie(RaterStrategie):

    def __init__(self):
        self.farben = list(Farbe)
        self.all_possible_codes = list(itertools.product(self.farben, repeat=5))
        self.candidates = self.all_possible_codes.copy()
        self.history = []
        self.last_guess = None


    def bewertung(self, secret_code, player_guess) -> Ergebnis:
        # Count black pegs: correct color in the correct position
        black = sum(secret_color == guess_color for secret_color, guess_color in zip(secret_code, player_guess))

        # Collect colors that are not in the correct position
        remaining_secret = [secret_color for secret_color, guess_color in zip(secret_code, player_guess) if secret_color != guess_color]
        remaining_guess = [guess_color for secret_color, guess_color in zip(secret_code, player_guess) if secret_color != guess_color]

        # Count white pegs: correct color, wrong position
        white = 0
        for color in set(remaining_guess):
            white += min(remaining_guess.count(color), remaining_secret.count(color))

        return Ergebnis(black, white)

    def code_raten(self) -> List[Farbe]:
        return [random.choice(list(Farbe)) for _ in range(5)]
