from typing import Protocol
class RateStrategie(Protocol):
    def code_raten(self):
        ...

class MeschRateStrategie(RateStrategie):
    def code_raten(self):
        pass
class KIRateStrategie(RateStrategie):
    def code_raten(self):
        pass