from supersuperhirn.strategy.KodiererStrategie import KodiererStrategie


class Kodierer:
    def __init__(self, strategie: KodiererStrategie):
        self.strategie = strategie
        self.code: list = []

    def code_festlegen(self):
        self.code = self.strategie.code_festlegen()
        return self.code

    def code_bewerten(self, versuch):
        return self.strategie.code_bewerten(versuch)
