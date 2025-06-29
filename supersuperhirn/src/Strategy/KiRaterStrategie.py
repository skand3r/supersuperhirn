import itertools
import random
from typing import List

from supersuperhirn.src.Model.Farbe import Farbe
from supersuperhirn.src.Strategy.RaterStrategie import RaterStrategie


class KiRaterStrategie(RaterStrategie):

    def __init__(self):
        self.farben = list(Farbe)
        self.all_possible_codes = list(itertools.product(self.farben, repeat=5))
        self.candidates = self.all_possible_codes.copy()
        self.history = []
        self.last_guess = None


    def code_raten(self) -> List[Farbe]:
        return [random.choice(list(Farbe)) for _ in range(5)]
