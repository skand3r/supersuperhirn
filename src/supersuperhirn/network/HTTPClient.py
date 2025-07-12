import requests

from supersuperhirn.network import Move
from supersuperhirn.network.IHTTPClient import IHTTPClient


class HTTPClient(IHTTPClient):
    def __init__(self, ip: str, port: str):
        self.server_url = f"http://{ip}:{port}"

    def sende_anfrage(self, move: Move) -> str:
        headers = {"Content-Type": "application/json"}
        response = requests.post(self.server_url, data=move.to_json(), headers=headers)
        response.raise_for_status()  # raises a HTTPError for errors (4xx or 5xx)
        return response.text

    def empfange_antwort(self, response: str) -> Move:
        return Move.from_json(response)

