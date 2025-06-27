from abc import ABC
from typing import List

from SuperSuperHirn.Model.Farbe import Farbe


class RaterStrategie(ABC):

    def codeRaten(self) -> List[Farbe]:
        ...