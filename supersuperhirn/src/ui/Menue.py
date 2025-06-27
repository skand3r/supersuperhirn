import Einstellungen


class Menue:

    def __init__(self):
        self.einstellungen = Einstellungen()

    def spracheWaehlen(self, einstellungen):
        einstellungen.spracheSetzen()

    def rolleWaehlen(self, einstellungen):
        einstellungen.rolleSetzen()

    def spielen(self, einstellungen):
        pass

    def spielBeenden(self, einstellungen):
        pass
