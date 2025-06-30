from supersuperhirn.core.Spielrunde import Spielrunde
from supersuperhirn.models.Kodierer import Kodierer
from supersuperhirn.models.Rater import Rater
from supersuperhirn.strategy.KiKodiererStrategie import KiKodiererStrategie
from supersuperhirn.strategy.KiRaterStrategie import KiRaterStrategie
from supersuperhirn.strategy.MenschKodiererStrategie import MenschKodiererStrategie
from supersuperhirn.strategy.MenschRaterStrategie import MenschRaterStrategie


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
