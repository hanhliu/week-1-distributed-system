# Client Code (test_client.py)
# Command-line client that reads from stdin, sends to server, prints response.
# Usage: python client.py <host> <port>
# Then type requests line by line:
# First line: version (1.0)
# Second line: command (e.g., SET key value)
# End with blank line or Ctrl+D to send.

import socket
import sys


def main(host='localhost', port=8080):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((host, port))
        print("Connected. Enter request (version on first line, command on second, end with blank line):")

        request_lines = []
        while True:
            line = sys.stdin.readline().strip()
            if not line:
                break
            request_lines.append(line)

        request = '\n'.join(request_lines) + '\n'
        sock.send(request.encode('utf-8'))

        response = sock.recv(4096).decode('utf-8')
        print("Response:")
        print(response.strip())


if __name__ == "__main__":
    if len(sys.argv) > 2:
        host = sys.argv[1]
        port = int(sys.argv[2])
    else:
        host = 'localhost'
        port = 8080
    main(host, port)