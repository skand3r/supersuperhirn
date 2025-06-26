from random import random
from typing import List

from ..Model.Farbe import Farbe
from ..Strategy.RaterStrategie import RaterStrategie


class KiRaterStrategie(RaterStrategie):

    def codeRaten(self) -> List[Farbe]:
        return [random.choice(list(Farbe)) for _ in range(5)]