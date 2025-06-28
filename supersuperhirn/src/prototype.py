from supersuperhirn.src.GameLogic.Spielrunde import Spielrunde
from supersuperhirn.src.Model.Kodierer import Kodierer
from supersuperhirn.src.Model.Rater import Rater
from supersuperhirn.src.Strategy.KiKodiererStrategie import KiKodiererStrategie
from supersuperhirn.src.Strategy.KiRaterStrategie import KiRaterStrategie
from supersuperhirn.src.Strategy.MenschKodiererStrategie import MenschKodiererStrategie
from supersuperhirn.src.Strategy.MenschRaterStrategie import MenschRaterStrategie


def choose_mode() -> Spielrunde:
    print("Wähle Modus:")
    print("1) Mensch Kodierer / KI Rater")
    print("2) KI Kodierer / Mensch Rater")
    print("3) KI Kodierer / KI Rater")
    mode = input("Modus: ")
    if mode.strip() == "1":
        kodierer = Kodierer(MenschKodiererStrategie())
        rater = Rater(KiRaterStrategie())
    elif mode.strip() == "2":
        kodierer = Kodierer(KiKodiererStrategie())
        rater = Rater(MenschRaterStrategie())
    else:
        kodierer = Kodierer(KiKodiererStrategie())
        rater = Rater(KiRaterStrategie())
    return Spielrunde(kodierer, rater)


def main():
    spiel = choose_mode()
    spiel.spielStarten()


if __name__ == "__main__":
    main()
