import socket
import json

HOST = "192.168.1.113"
PORT = 2222

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(3)

print(f"[SERVER] Listening on {HOST}:{PORT}...")

while True:
    communication_socket, address = server.accept()
    print(f"[SERVER] Connected to {address}")

    try:
        message = communication_socket.recv(4096).decode("utf-8")
        print("[SERVER] Received raw data:", message)

        # Try to parse as JSON (assuming it's a Move object)
        try:
            move_data = json.loads(message)
            print("[SERVER] Parsed Move object:", move_data)

            # Simulate a server response — modify the value
            move_data["value"] = "Acknowledged: " + move_data["value"]
            response = json.dumps(move_data)
        except json.JSONDecodeError:
            print("[SERVER] Invalid JSON received.")
            response = json.dumps({"error": "Invalid JSON"})

        communication_socket.send(response.encode("utf-8"))

    except Exception as e:
        print(f"[SERVER] Error: {e}")

    finally:
        communication_socket.close()
        print(f"[SERVER] Connection with {address} closed")
