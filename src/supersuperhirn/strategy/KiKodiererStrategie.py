import random
from typing import List

from src.supersuperhirn.models.Ergebnis import Ergebnis
from src.supersuperhirn.models.Farbe import Farbe
from src.supersuperhirn.strategy.KodiererStrategie import KodiererStrategie


class KiKodiererStrategie(KodiererStrategie):

    def __init__(self):
        self.code: List[Farbe] = []

    def code_festlegen(self) -> List[Farbe]:
        self.code = [random.choice(list(Farbe)) for _ in range(5)]
        print(self.code)
        return self.code

    def code_bewerten(self, versuch: List[Farbe]) -> Ergebnis:
        schwarz = 0
        rest_code = []
        rest_guess = []
        for i, farbe in enumerate(versuch):
            if farbe == self.code[i]:
                schwarz += 1
            else:
                rest_code.append(self.code[i])
                rest_guess.append(versuch[i])

        weiss = 0
        for farbe in rest_guess:
            if farbe in rest_code:
                weiss += 1
                rest_code.remove(farbe)

        return Ergebnis(schwarz, weiss)
