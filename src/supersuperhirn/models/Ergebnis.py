class Ergebnis:

    def __init__(self, schwarz: int = 0, weiss: int = 0):
        self.schwarz = schwarz
        self.weiss = weiss

    def __repr__(self) -> str:
        return f"{self.schwarz} schwarz, {self.weiss} weiss"

    def __eq__(self, other):
        """
        Compares object values.
        Without it Ergebnis(1, 0) == Ergebnis(1, 0) doesn't work
        :param Ergebnis:
        :return: Boolean
        """
        if not isinstance(other, Ergebnis):
            return NotImplemented
        return self.schwarz == other.schwarz and self.weiss == other.weiss
