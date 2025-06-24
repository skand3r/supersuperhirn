from Model import RateStrategie


class Rater:
    def __init__(self, strategie: RateStrategie):
        self.strategie = strategie

    def rate(self):
        return self.strategie.code_raten()



