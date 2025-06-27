from random import random
from typing import List


from SuperSuperHirn.Model.Ergebnis import Ergebnis
from SuperSuperHirn.Model.Farbe import Farbe
from SuperSuperHirn.Strategy.KodiererStrategie import KodiererStrategie


class KiKodiererStrategie(KodiererStrategie):

    def __init__(self):
        self.code: List[Farbe] = []


    def code_festlegen(self) -> List[Farbe]:
        self.code = [random.choice(list(Farbe)) for _ in range(5)]
        return self.code

    def code_bewerten(self) -> Ergebnis:
        #TODO: logic to find out black and white pins
        schwarz = 0
        weiss = 0
        return Ergebnis(schwarz, weiss)
