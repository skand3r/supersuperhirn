from typing import List

from supersuperhirn.models.Ergebnis import Ergebnis
from supersuperhirn.models.Farbe import Farbe
from supersuperhirn.strategy.KodiererStrategie import KodiererStrategie


class MenschKodiererStrategie(KodiererStrategie):

    def __init__(self):
        self.code: List[Farbe] = []

    def _eingabe_farbe(self, prompt: str) -> Farbe:
        while True:
            value = input(prompt).strip().upper()
            try:
                return Farbe[value]
            except KeyError:
                print("Unbekannte Farbe. Mögliche Werte:", [f.name for f in Farbe])

    def code_festlegen(self) -> List[Farbe]:
        print("Bitte geheimen code festlegen. Farben: ", [f.name for f in Farbe])
        self.code = [self._eingabe_farbe(f"Farbe {i + 1}: ") for i in range(5)]
        return self.code

    def code_bewerten(self, versuch: List[Farbe]) -> Ergebnis:
        print("Rateversuch der KI:", [f.name for f in versuch])
        schwarz = int(input("Anzahl schwarzer Pins: "))
        weiss = int(input("Anzahl weißer Pins: "))
        return Ergebnis(schwarz, weiss)
