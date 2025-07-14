import socket
from supersuperhirn.network.Move import Move
from supersuperhirn.network.IHTTPClient import IHTTPClient


class SocketClient(IHTTPClient):
    def __init__(self, ip: str, port: int):
        self.server_ip = ip
        self.server_port = port

    def sende_anfrage(self, move: Move) -> str:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((self.server_ip, self.server_port))
            s.sendall(move.to_json().encode("utf-8"))

            response_data = s.recv(4096)  # You may want to expand this for larger messages
            return response_data.decode("utf-8")

    def empfange_antwort(self, response: str) -> Move:
        return Move.from_json(response)

if __name__ == "__main__":
    client = SocketClient("192.168.1.113", 2222)
    gamerid = input("Enter your name: ")

    while True:
        guess = input("Enter guess (4 digits): ")
        move = Move(gameid=1, gamerid=gamerid, positions=4, colors=6, value=guess)
        response_str = client.sende_anfrage(move)
        move_response = client.empfange_antwort(response_str)

        print("[CLIENT] Server responded with:", move_response.value)
        if move_response.value in ["win", "lose"]:
            break

