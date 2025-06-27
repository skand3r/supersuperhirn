from SuperSuperHirn.Model.Kodierer import Kodierer
from SuperSuperHirn.Model.Rater import Rater
from SuperSuperHirn.Strategy.MenschKodiererStrategie import MenschKodiererStrategie
from SuperSuperHirn.Strategy.KiKodiererStrategie import KiKodiererStrategie
from SuperSuperHirn.Strategy.MenschRaterStrategie import MenschRaterStrategie
from SuperSuperHirn.Strategy.KiRaterStrategie import KiRaterStrategie
from SuperSuperHirn.GameLogic.Spielrunde import Spielrunde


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
