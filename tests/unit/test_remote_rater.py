import unittest
from unittest.mock import Mock
from src.supersuperhirn.network import HTTPClient
from src.supersuperhirn.network.Move import Move
from src.supersuperhirn.network.RemoteRater import RemoteRater


class TestRemoteRater(unittest.TestCase):

    def setUp(self):
        # Erstelle einfachen Mock statt MagicMock
        self.mock_http_client = Mock()
        self.gamer_id = "TestPlayer123"
        self.remote_rater = RemoteRater(client=self.mock_http_client, gamerid=self.gamer_id)

    def test_code_raten_sends_correct_move_and_receives_feedback(self):
        # Testdaten
        game_id = 123
        positions = 6
        colors = 6
        guessed_value = "1,2,3,4,5,6"
        feedback_value = "7,8,,,8,7"  # Feedback als Beispiel

        # Eingabe-Move
        input_move = Move(
            gameid=game_id,
            gamerid=self.gamer_id,
            positions=positions,
            colors=colors,
            value=guessed_value
        )

        # Erwartetes Feedback-Move-Objekt
        expected_feedback_move = Move(
            gameid=game_id,
            gamerid=self.gamer_id,
            positions=positions,
            colors=colors,
            value=feedback_value
        )

        # Mock-Konfiguration
        feedback_json = expected_feedback_move.to_json()
        self.mock_http_client.sende_anfrage.return_value = feedback_json
        self.mock_http_client.empfange_antwort.return_value = expected_feedback_move

        # Methode testen
        result_move = self.remote_rater.code_raten(game_id, positions, colors, guessed_value)


        # Assertions
        self.mock_http_client.empfange_antwort.assert_called_once_with(feedback_json)
        self.assertEqual(result_move.value, feedback_value)
        self.assertEqual(result_move.gameid, game_id)
        self.assertEqual(result_move.gamerid, self.gamer_id)
