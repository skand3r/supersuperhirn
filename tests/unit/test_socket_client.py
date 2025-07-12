import unittest
import threading
import socket
import json
import time

from supersuperhirn.network.socket_client import SocketClient
from supersuperhirn.network.Move import Move

HOST = "127.0.0.1"
PORT = 9999


def mock_server(expected_data, response_data):
    """Minimal mock server that handles a single client connection."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, PORT))
        server.listen(1)
        conn, addr = server.accept()
        with conn:
            data = conn.recv(4096).decode("utf-8")
            assert json.loads(data) == expected_data  # basic check
            conn.send(json.dumps(response_data).encode("utf-8"))


class TestSocketClient(unittest.TestCase):
    def test_sende_anfrage_and_empfange_antwort(self):
        # Create Move object and expected server response
        move = Move(gameid=1, gamerid="Player1", positions=4, colors=6, value="1234")
        expected_response = {
            "gameid": 1,
            "gamerid": "Player1",
            "positions": 4,
            "colors": 6,
            "value": "ACK: 1234"
        }

        # Start mock server in a thread
        server_thread = threading.Thread(
            target=mock_server,
            args=(json.loads(move.to_json()), expected_response),
            daemon=True
        )
        server_thread.start()

        # Give the server a moment to start
        time.sleep(0.1)

        # Create client and make request
        client = SocketClient(HOST, PORT)
        response_str = client.sende_anfrage(move)
        move_response = client.empfange_antwort(response_str)

        # Assertions
        self.assertEqual(move_response.value, "ACK: 1234")
        self.assertEqual(move_response.gameid, 1)
        self.assertEqual(move_response.gamerid, "Player1")
        self.assertEqual(move_response.positions, 4)
        self.assertEqual(move_response.colors, 6)


if __name__ == '__main__':
    unittest.main()
