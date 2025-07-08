import requests
from src.supersuperhirn.network.HTTPClient import HTTPClient
from src.supersuperhirn.network.RemoteRater import RemoteRater


def main():
    # values for a new game
    server_ip = "141.45.36.152"
    server_port = "5001"
    gamer_id = "MeinSpieler123"
    initial_positions = 4
    initial_colors = 6

    # helping var
    server_url = f"http://{server_ip}:{server_port}"

    print(f"Versuche, eine Verbindung zum Server '{server_url}' herzustellen...")

    try:
        http_client = HTTPClient(server_ip, server_port)
        remote_rater = RemoteRater(client=http_client, gamerid=gamer_id)

        print(
            f"Spieler '{gamer_id}' versucht, ein neues Spiel zu starten mit {initial_positions} Positionen und {initial_colors} Farben."
        )

        # start a new game
        initial_game_move = remote_rater.start_game(
            positions=initial_positions, colors=initial_colors
        )

        # check if a new game started successfully
        if initial_game_move.gameid != 0:
            print(f"Spiel erfolgreich gestartet! Game ID: {initial_game_move.gameid}")

            current_game_id = initial_game_move.gameid

            # first guess
            guess_value = "1,2,3,4"
            print(f"\nVersuche, den Code zu raten: {guess_value}")
            feedback_move = remote_rater.code_raten(
                gameid=current_game_id,
                positions=initial_positions,
                colors=initial_colors,
                value=guess_value,
            )

            print(f"Feedback vom Server für den Rateversuch: {feedback_move.value}")
            print(
                f"Empfangenes Move-Objekt: GameID={feedback_move.gameid}, GamerID={feedback_move.gamerid}, "
                f"Positions={feedback_move.positions}, Colors={feedback_move.colors}, Value={feedback_move.value}"
            )

        else:
            print(
                "Fehler: Spiel konnte nicht gestartet werden. Möglicherweise hat der Server keine gültige Game ID zurückgegeben."
            )

    except requests.exceptions.ConnectionError as e:
        print(f"Verbindungsfehler zum Server '{server_url}': {e}")
        print(
            "Stellen Sie sicher, dass der Server läuft und unter dieser URL erreichbar ist."
        )
    except requests.exceptions.HTTPError as e:
        print(f"HTTP-Fehler beim Kommunizieren mit dem Server: {e}")
        print(f"Status Code: {e.response.status_code}")
        print(f"Antworttext: {e.response.text}")
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")


if __name__ == "__main__":
    main()
