import socket
from supersuperhirn.network.Move import Move

HOST = "192.168.1.113"
PORT = 2222

MAX_TURNS = 10
SECRET_CODE = "1234"

# Keeps track of how many turns each player has used
player_turns = {}

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(5)

print(f"[SERVER] Running on {HOST}:{PORT}...")

while True:
    client_socket, addr = server.accept()
    with client_socket:
        print(f"[SERVER] Connected by {addr}")
        data = client_socket.recv(4096).decode("utf-8")
        if not data:
            continue

        move = Move.from_json(data)
        gamerid = move.gamerid
        guess = move.value

        player_turns.setdefault(gamerid, 0)
        player_turns[gamerid] += 1
        turn = player_turns[gamerid]

        print(f"[SERVER] Received guess from {gamerid}: {guess} (turn {turn})")

        # Evaluate guess
        correct_positions = sum(a == b for a, b in zip(guess, SECRET_CODE))
        correct_colors = sum(min(guess.count(c), SECRET_CODE.count(c)) for c in set(guess)) - correct_positions

        if guess == SECRET_CODE:
            result = "win"
        elif turn >= MAX_TURNS:
            result = "lose"
        else:
            result = f"{correct_positions} correct place(s), {correct_colors} correct color(s)"

        response_move = Move(
            gameid=move.gameid,
            gamerid=move.gamerid,
            positions=move.positions,
            colors=move.colors,
            value=result
        )

        client_socket.sendall(response_move.to_json().encode("utf-8"))
        print(f"[SERVER] Sent response: {result}\n")
