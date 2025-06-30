import random
from typing import List

from src.supersuperhirn.models.Farbe import Farbe
from ..strategy.RaterStrategie import RaterStrategie


class KiRaterStrategie(RaterStrategie):

    def code_raten(self, feedback) -> List[Farbe]:
        return [random.choice(list(Farbe)) for _ in range(5)]
