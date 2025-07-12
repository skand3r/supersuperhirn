from typing import Optional

from .Ergebnis import Ergebnis
from ..strategy.RaterStrategie import RaterStrategie


class Rater:
    def __init__(self, strategie: RaterStrategie):
        self.strategie = strategie

    def rate(self, ergebnis: Optional[Ergebnis] = None):
        return self.strategie.code_raten(ergebnis)
