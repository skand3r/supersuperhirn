import socket

HOST = "192.168.1.114"
PORT = 2222

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(3)

while True:
   communication_socket, address =  server.accept()
   print(f"connected to {address}")
   message = communication_socket.recv(1024).decode("utf-8")
   print(message)
   communication_socket.send("got your move".encode("utf-8"))
   communication_socket.close()
   print(f"connection with {address} ended")

