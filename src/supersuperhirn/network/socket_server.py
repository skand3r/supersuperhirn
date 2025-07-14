import socket
import uuid
from supersuperhirn.network.Move import Move

HOST = "192.168.1.113"
PORT = 2222
MAX_TURNS = 10

# Game state structure: {gameid: {"code": SECRET_CODE, "turns": {gamerid: turn_count}}}
games = {}

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(5)

print(f"[SERVER] Running on {HOST}:{PORT}...")

def generate_secret_code(length=4, colors=6):
    from random import choices
    return ''.join(choices([str(i) for i in range(colors)], k=length))

while True:
    client_socket, addr = server.accept()
    with client_socket:
        print(f"[SERVER] Connected by {addr}")
        data = client_socket.recv(4096).decode("utf-8")
        if not data:
            continue

        move = Move.from_json(data)
        gamerid = move.gamerid

        # Handle new game request
        if move.gameid == 0:
            new_gameid = str(uuid.uuid4())
            secret = generate_secret_code(length=move.positions, colors=move.colors)
            games[new_gameid] = {"code": secret, "turns": {}}

            print(f"[SERVER] New game created with id {new_gameid} and secret {secret}")

            response_move = Move(
                gameid=new_gameid,
                gamerid=gamerid,
                positions=move.positions,
                colors=move.colors,
                value="new_game"
            )
            client_socket.sendall(response_move.to_json().encode("utf-8"))
            continue

        gameid = move.gameid
        guess = move.value

        if gameid not in games:
            print(f"[SERVER] Unknown gameid: {gameid}")
            continue

        game_data = games[gameid]
        secret_code = game_data["code"]
        player_turns = game_data["turns"]

        # Track player turns
        player_turns.setdefault(gamerid, 0)
        player_turns[gamerid] += 1
        turn = player_turns[gamerid]

        print(f"[SERVER] Received guess from {gamerid}: {guess} (turn {turn})")

        # Evaluate guess
        correct_positions = sum(a == b for a, b in zip(guess, secret_code))
        correct_colors = sum(min(guess.count(c), secret_code.count(c)) for c in set(guess)) - correct_positions

        if guess == secret_code:
            result = "win"
        elif turn >= MAX_TURNS:
            result = "lose"
        else:
            result = f"{correct_positions} correct place(s), {correct_colors} correct color(s)"

        response_move = Move(
            gameid=gameid,
            gamerid=gamerid,
            positions=move.positions,
            colors=move.colors,
            value=result
        )

        client_socket.sendall(response_move.to_json().encode("utf-8"))
        print(f"[SERVER] Sent response: {result}\n")
