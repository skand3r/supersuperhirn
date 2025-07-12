import unittest

from supersuperhirn.strategy.KiKodiererStrategie import KiKodiererStrategie
from supersuperhirn.strategy.KiRaterStrategie import KiRaterStrategie
from supersuperhirn.models.Farbe import Farbe
from supersuperhirn.models.Ergebnis import Ergebnis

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

    def test_invalid_feedback_raises_value_error(self):
        ki = KiRaterStrategie()

        ki.code_raten()

        invalid_feedback = Ergebnis(4, 3)

        with self.assertRaises(ValueError) as context:
            ki.code_raten(invalid_feedback)

        self.assertIn("Ungültiges Feedback", str(context.exception))


    def test_repeating_incorrect_feedback_until_no_candidates(self):
        fixed_code = [Farbe.ROT, Farbe.BLAU, Farbe.GRUEN, Farbe.GELB, Farbe.SCHWARZ]

        ki = KiRaterStrategie()
        kodierer = KiKodiererStrategie()
        kodierer.code = fixed_code

        max_attempts = 10
        attempts = 0

        invalid_feedback = Ergebnis(0, 0)

        with self.assertRaises(ValueError) as context:
            while attempts < max_attempts:
                feedback = ki.code_raten(invalid_feedback)
                print(f"Feedback {attempts}: {feedback}")
                attempts += 1

        self.assertIn("Kein möglicher Code mehr übrig", str(context.exception))
        self.assertLess(attempts, max_attempts, "Fehler wurde nicht rechtzeitig ausgelöst!")


if __name__ == "__main__":
    unittest.main()
