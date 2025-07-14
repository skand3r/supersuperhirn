from supersuperhirn.core import Spielrunde
from supersuperhirn.models.Ergebnis import Ergebnis


class Spielbrett:
    def __init__(self):
        self.spielErgebnis: list[Ergebnis] = []
        self.spielRunde = Spielrunde()

    def ergebnisZeigen():
        pass
