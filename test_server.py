# Server Code (test_server.py)
# This is a TCP server using select() for multiplexing.
# It handles KV store in memory.
# Logs requests and responses with timestamps.
# Protocol:
# - Requests are text-based, line-terminated with \n
# - First line: VERSION (e.g., 1.0)
# - Second line: COMMAND [ARGS]
#   - GET <key>
#   - SET <key> <value> (value can have spaces)
#   - DEL <key>
#   - STATS
# - Responses: <status_code> <status_message>\n[data if any]\n
# - Status codes: 200 OK, 400 BAD_REQUEST, 404 NOT_FOUND, 500 INTERNAL_ERROR
# Idempotent: GET/STATS always return same if state unchanged; DEL on non-existent key always 404.

import socket
import select
import time
import logging
import sys

# Setup logging
logging.basicConfig(filename='server.log', level=logging.INFO, format='%(asctime)s - %(message)s')

KV_STORE = {}  # In-memory KV store


def handle_request(data):
    lines = data.strip().split('\n')
    if len(lines) < 2:
        return "400 BAD_REQUEST\n"

    version = lines[0].strip()
    if version != "1.0":
        return "400 BAD_REQUEST Missing or invalid version\n"

    command_parts = lines[1].strip().split()
    if not command_parts:
        return "400 BAD_REQUEST No command\n"

    cmd = command_parts[0].upper()

    if cmd == "GET":
        if len(command_parts) != 2:
            return "400 BAD_REQUEST Invalid GET format\n"
        key = command_parts[1]
        value = KV_STORE.get(key)
        if value is None:
            return "404 NOT_FOUND\n"
        return f"200 OK\n{value}\n"

    elif cmd == "SET":
        if len(command_parts) < 3:
            return "400 BAD_REQUEST Invalid SET format, missing value\n"
        key = command_parts[1]
        value = ' '.join(command_parts[2:])
        KV_STORE[key] = value
        return "200 OK\n"

    elif cmd == "DEL":
        if len(command_parts) != 2:
            return "400 BAD_REQUEST Invalid DEL format\n"
        key = command_parts[1]
        if key in KV_STORE:
            del KV_STORE[key]
            return "200 OK\n"
        else:
            return "404 NOT_FOUND\n"  # Idempotent: always 404 if not found

    elif cmd == "STATS":
        if len(command_parts) != 1:
            return "400 BAD_REQUEST Invalid STATS format\n"
        num_keys = len(KV_STORE)
        return f"200 OK\n{num_keys}\n"

    else:
        return "400 BAD_REQUEST Unknown command\n"


def main(port=8080):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(('localhost', port))
    server_socket.listen(5)
    server_socket.setblocking(False)

    logging.info("Server started on localhost:%d", port)
    print(f"Server listening on localhost:{port}")

    sockets = [server_socket]
    buffers = {}  # conn -> data buffer

    while True:
        readable, _, _ = select.select(sockets, [], [])

        for sock in readable:
            if sock == server_socket:
                conn, addr = server_socket.accept()
                conn.setblocking(False)
                sockets.append(conn)
                buffers[conn] = ""
                logging.info(f"New connection from {addr}")

            else:
                try:
                    data = sock.recv(1024).decode('utf-8')
                    if not data:
                        # Connection closed
                        logging.info(f"Connection closed")
                        sock.close()
                        sockets.remove(sock)
                        del buffers[sock]
                        continue

                    buffers[sock] += data

                    # Assume single request per recv for simplicity; in real, handle multi
                    if '\n\n' in buffers[sock] or buffers[sock].endswith('\n'):  # Crude delimiter
                        request = buffers[sock]
                        buffers[sock] = ""

                        # Log request
                        logging.info(f"Request: {request.strip()}")

                        response = handle_request(request)

                        # Log response
                        logging.info(f"Response: {response.strip()}")

                        sock.send(response.encode('utf-8'))

                except Exception as e:
                    logging.error(f"Error: {e}")
                    sock.close()
                    sockets.remove(sock)
                    del buffers[sock]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    else:
        port = 8080
    main(port)