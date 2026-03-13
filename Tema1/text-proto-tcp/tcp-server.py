import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return "OK record added"

    def get(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            return f"DATA {self.data[key]}"

    def remove(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            del self.data[key]
            return "OK value deleted"

    def list_all(self):
        with self.lock:
            items = ",".join(f"{k}={v}" for k, v in self.data.items())
            return f"DATA|{items}"

    def count(self):
        with self.lock:
            return f"DATA {len(self.data)}"

    def clear(self):
        with self.lock:
            self.data.clear()
            return "OK all data deleted"

    def update(self, key, value):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            self.data[key] = value
            return "OK data updated"

    def pop(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            value = self.data.pop(key)
            return f"DATA {value}"

state = State()

def process_command(command):
    parts = command.split()
    cmd = parts[0].upper()

    if cmd == "ADD":
        return state.add(parts[1], ' '.join(parts[2:]))
    elif cmd == "GET":
        return state.get(parts[1])
    elif cmd == "REMOVE":
        return state.remove(parts[1])
    elif cmd == "LIST":
        return state.list_all()
    elif cmd == "COUNT":
        return state.count()
    elif cmd == "CLEAR":
        return state.clear()
    elif cmd == "UPDATE":
        return state.update(parts[1], ' '.join(parts[2:]))
    elif cmd == "POP":
        return state.pop(parts[1])
    elif cmd == "QUIT":
        return "QUIT"
    else:
        return "ERROR unknown command"

def handle_client(client_socket):
    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                command = data.decode('utf-8').strip()
                response = process_command(command)

                response_data = f"{len(response)} {response}".encode('utf-8')
                client_socket.sendall(response_data)

                if response == "QUIT":
                    break

            except Exception as e:
                client_socket.sendall(f"Error: {str(e)}".encode('utf-8'))
                break

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            print(f"[SERVER] Connection from {addr}")
            threading.Thread(target=handle_client, args=(client_socket,)).start()

if __name__ == "__main__":
    start_server()