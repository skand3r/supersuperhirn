from typing import List, Optional

from ..models.Ergebnis import Ergebnis
from ..models.Farbe import Farbe
from ..strategy.RaterStrategie import RaterStrategie


class MenschRaterStrategie(RaterStrategie):

    def _eingabe_farbe(self, prompt: str) -> Farbe:
        while True:
            value = input(prompt).strip().upper()
            try:
                return Farbe[value]
            except KeyError:
                print("Unbekannte Farbe. Mögliche Werte:", [f.name for f in Farbe])

    def code_raten(self, ergebnis: Optional[Ergebnis] = None) -> List[Farbe]:
        print("Bitte einen Tipp eingeben. Verfügbare Farben:", [f.name for f in Farbe])
        return [self._eingabe_farbe(f"Farbe {i + 1}: ") for i in range(5)]
