from ..strategy.RaterStrategie import RaterStrategie


class Rater:
    def __init__(self, strategie: RaterStrategie):
        self.strategie = strategie

    def rate(self, ergebnis):
        return self.strategie.code_raten(ergebnis)
