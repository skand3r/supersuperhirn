import unittest

from src.supersuperhirn.strategy.KiKodiererStrategie import KiKodiererStrategie
from src.supersuperhirn.strategy.KiRaterStrategie import KiRaterStrategie
from src.supersuperhirn.models.Farbe import Farbe


class TestKiRaterStrategie(unittest.TestCase):
    def test_ki_finds_secret_code(self):
        fixed_code = [Farbe.ROT, Farbe.BLAU, Farbe.GRUEN, Farbe.GELB, Farbe.SCHWARZ]

        ki = KiRaterStrategie()
        kodierer = KiKodiererStrategie()
        kodierer.code = fixed_code

        feedback = None
        max_attempts = 10
        attempts = 0

        while attempts < max_attempts:
            guess = ki.code_raten(feedback)
            print(f"Guess {attempts}: {guess}")

            feedback = kodierer.code_bewerten(guess)
            print(f"Feedback {attempts}: {feedback}\n")

            if feedback.schwarz == 5:
                print(f"Code geknackt in {attempts} Versuchen!")
                break

            attempts += 1

        self.assertEqual(feedback.schwarz, 5)
        self.assertLessEqual(attempts, max_attempts)


if __name__ == "__main__":
    unittest.main()
