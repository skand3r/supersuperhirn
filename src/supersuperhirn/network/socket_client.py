import socket
from supersuperhirn.network.Move import Move
from supersuperhirn.network.IHTTPClient import IHTTPClient
from supersuperhirn.network.RemoteRater import RemoteRater


class SocketClient(IHTTPClient):
    def __init__(self, ip: str, port: int):
        self.server_ip = ip
        self.server_port = port

    def sende_anfrage(self, move: Move) -> str:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((self.server_ip, self.server_port))

            json_data = move.to_json()
            s.sendall(json_data.encode("utf-8"))

            response_data = s.recv(4096)
            decoded = response_data.decode("utf-8")

            if not decoded.strip():
                raise ValueError("Empty response from server.")

            return decoded

    def empfange_antwort(self, response: str) -> Move:
        return Move.from_json(response)

if __name__ == "__main__":
    client = SocketClient("192.168.1.113", 2222)
    gamerid = input("Enter your name: ")
    rater = RemoteRater(client, gamerid)

    # Start a new game
    print("Starting new game...")
    start_move = rater.start_game(positions=4, colors=6)
    gameid = start_move.gameid
    print(f"Game started. Your game ID: {gameid}")

    while True:
        guess = input("Enter your guess (e.g., 1234): ")
        move = rater.code_raten(gameid, positions=4, colors=6, value=guess)
        print("[CLIENT] Server responded with:", move.value)

        if move.value in ["win", "lose"]:
            break