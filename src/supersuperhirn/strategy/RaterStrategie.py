from abc import ABC
from typing import List, Optional

from ..models.Ergebnis import Ergebnis
from ..models.Farbe import Farbe


class RaterStrategie(ABC):

    def codeRaten(self, ergebnis: Optional[Ergebnis] = None) -> List[Farbe]: ...
