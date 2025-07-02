import requests
from src.supersuperhirn.network import Move
from src.supersuperhirn.network.IHTTPClient import IHTTPClient


class HTTPClient(IHTTPClient):
    def __init__(self, server_url: str):
        self.server_url = server_url

    def sende_anfrage(self, move: Move) -> str:
        headers = {'Content-Type': 'application/json'}
        response = requests.post(self.server_url, data=move.to_json(), headers=headers)
        response.raise_for_status() # raises a HTTPError for errors (4xx or 5xx)
        return response.text

    def empfange_antwort(self, response: str) -> Move:
        return Move.from_json(response)
