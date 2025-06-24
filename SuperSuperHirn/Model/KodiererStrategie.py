from typing import Protocol
class KodiererStrategie(Protocol):
    def code_festlegen(self):
        ...

    def code_bewerten(self):
        ...

class MeschKodiererStrategie(KodiererStrategie):
    def code_festlegen(self):
        pass

    def code_bewerten(self):
        pass

class KIKodiererStrategie(KodiererStrategie):
    def code_festlegen(self):
        pass

    def code_bewerten(self):
        pass