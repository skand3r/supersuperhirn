from ..Model import Farbe

class Spielrunde:

    MAX_VERSUCHE = 10

    def __init__(self):
        self.versuche = 0
        self.farben: list[Farbe] = []


    def spielStarten(self):
        pass

    def spielAbbrechen(self):
        pass

    def sessionBeenden(self):
        pass