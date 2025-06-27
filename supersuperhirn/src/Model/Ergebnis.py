class Ergebnis:

    def __init__(self, schwarz: int = 0, weiss: int = 0):
        self.schwarz = schwarz
        self.weiss = weiss

    def __repr__(self) -> str:
        return f"{self.schwarz} schwarz, {self.weiss} weiss"
