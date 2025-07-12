import unittest

from supersuperhirn.src.Model.Farbe import Farbe
from supersuperhirn.src.Strategy.KiKodiererStrategie import KiKodiererStrategie


class TestKiKodiererStrategie(unittest.TestCase):

    def test_code_festlegen_length_and_values(self):
        strategy = KiKodiererStrategie()
        code = strategy.code_festlegen()
        assert isinstance(code, list) # checks that the code is a list
        assert len(code) == 5 # should be length 5
        # all elements should be of instance of Farbe
        for c in code:
            assert isinstance(c, Farbe)

    def test_code_bewerten_all_black(self):
        strategy = KiKodiererStrategie()
        strategy.code = [Farbe.ROT, Farbe.BLAU , Farbe.GRUEN, Farbe.GELB, Farbe.ORANGE]
        guess = [Farbe.ROT, Farbe.BLAU , Farbe.GRUEN, Farbe.GELB, Farbe.ORANGE]
        feedback = strategy.code_bewerten(guess)
        assert feedback.schwarz == 5 and feedback.weiss == 0

    def test_code_bewerten_all_white(self):
        strategy = KiKodiererStrategie()
        strategy.code = [Farbe.ROT, Farbe.BLAU, Farbe.GRUEN, Farbe.GELB, Farbe.ORANGE]
        guess = [Farbe.BLAU, Farbe.ROT, Farbe.GELB, Farbe.ORANGE, Farbe.GRUEN]
        feedback = strategy.code_bewerten(guess)
        assert feedback.schwarz == 0 and feedback.weiss == 5

    #normale Vorgehen
    def test_code_bewerten_mixed(self):
        strategy = KiKodiererStrategie()
        strategy.code = [Farbe.ROT, Farbe.BLAU, Farbe.GRUEN, Farbe.GELB, Farbe.ORANGE]
        guess = [Farbe.ROT, Farbe.GRUEN, Farbe.BLAU, Farbe.SCHWARZ, Farbe.WEISS]
        feedback = strategy.code_bewerten(guess)
        assert feedback.schwarz == 1 and feedback.weiss == 2
