from ..models.Ergebnis import Ergebnis
from ..models.Kodierer import Kodierer
from ..models.Rater import Rater


class Spielrunde:

    MAX_VERSUCHE = 10

    def __init__(self, kodierer: Kodierer, rater: Rater):
        self.versuche = 0
        self.kodierer = kodierer
        self.rater = rater
        self.ergebnisse: list[Ergebnis] = []

    def spielStarten(self):
        self.kodierer.code_festlegen()
        while self.versuche < self.MAX_VERSUCHE:
            last_feedback = self.ergebnisse[-1] if self.ergebnisse else None
            versuch = self.rater.rate(last_feedback)
            ergebnis = self.kodierer.code_bewerten(versuch)
            self.ergebnisse.append(ergebnis)
            self.versuche += 1

            print(self.kodierer.code)

            print(f"Versuch {self.versuche}: {[f.name for f in versuch]} -> {ergebnis}")

            if ergebnis.schwarz == 5:
                print("Der Rater hat gewonnen!")
                return True
        print("Keine Versuche mehr. Game Over!")
        return False

    def spielAbbrechen(self):
        print("Spiel abgebrochen")

    def sessionBeenden(self):
        print("Session beendet")
