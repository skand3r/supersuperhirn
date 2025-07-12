import itertools
from typing import List, Optional

from supersuperhirn.models.Ergebnis import Ergebnis
from supersuperhirn.models.Farbe import Farbe
from ..strategy.RaterStrategie import RaterStrategie


class KiRaterStrategie(RaterStrategie):
    """
    KI strategy that guesses the secret color code by filtering all possible candidates
    based on feedback from previous attempts.

    Example of usage:
        secret_code = [Farbe.ROT, Farbe.GRUEN, Farbe.BLAU, Farbe.GELB, Farbe.SCHWARZ]
        ki = KiRaterStrategie()
        kodierer = KiKodiererStrategie()
        feedback = None

        guess = ki.code_raten(feedback)
        feedback = kodierer.code_bewerten(guess)
    """

    def __init__(self):
        self.farben = list(Farbe)
        self.all_possible_codes = list(itertools.product(self.farben, repeat=5))
        self.candidates = self.all_possible_codes.copy()
        self.history = []
        self.last_guess = None

    def bewertung(self, secret_code, player_guess) -> Ergebnis:
        # Count black pegs: correct color in the correct position
        black = sum(
            secret_color == guess_color
            for secret_color, guess_color in zip(secret_code, player_guess)
        )

        # Collect colors that are not in the correct position
        remaining_secret = [
            secret_color
            for secret_color, guess_color in zip(secret_code, player_guess)
            if secret_color != guess_color
        ]
        remaining_guess = [
            guess_color
            for secret_color, guess_color in zip(secret_code, player_guess)
            if secret_color != guess_color
        ]

        # Count white pegs: correct color, wrong position
        white = 0
        for color in set(remaining_guess):
            white += min(remaining_guess.count(color), remaining_secret.count(color))

        return Ergebnis(black, white)

    def code_raten(self, feedback: Optional[Ergebnis] = None) -> List[Farbe]:
        # If feedback from last guess is available, filter out impossible codes
        if feedback is not None and self.last_guess is not None:
            if feedback.schwarz + feedback.weiss > 5 or feedback.schwarz < 0 or feedback.weiss < 0:
                raise ValueError("Ungültiges Feedback: Mehr Pegs als möglich.")

            self.history.append((self.last_guess, feedback))
            self.candidates = [
                possible_code
                for possible_code in self.candidates
                if all(
                    self.bewertung(possible_code, previous_guess) == previous_feedback
                    for previous_guess, previous_feedback in self.history
                )
            ]

        if not self.candidates:
            raise ValueError("Logischer Fehler: Kein möglicher Code mehr übrig. Feedback war wahrscheinlich falsch.")

        # Select the next guess from remaining valid candidates
        self.last_guess = self.candidates[0]
        return list(self.last_guess)
