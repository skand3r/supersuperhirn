import random
from typing import List

from supersuperhirn.src.Model.Farbe import Farbe
from supersuperhirn.src.Strategy.RaterStrategie import RaterStrategie


class KiRaterStrategie(RaterStrategie):

    def code_raten(self) -> List[Farbe]:
        return [random.choice(list(Farbe)) for _ in range(5)]
