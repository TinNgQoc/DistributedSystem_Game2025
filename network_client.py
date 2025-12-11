import socket
import threading
import json
import queue
import time

class NetworkClient:
    def __init__(self, host='127.0.0.1', port=9009, player_id='p1'):
        self.host = host
        self.port = port
        self.player_id = player_id
        self.sock = None
        self.send_queue = queue.Queue()
        self.local_state = None
        self.running = False
        self.lock = threading.Lock()
        self.last_action_time = 0
        self.action_cooldown = 0.1  # 100ms between actions

    def connect(self):
        """Connect to game server"""
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.sock.connect((self.host, self.port))
            print(f"Connected to server at {self.host}:{self.port}")
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False
        
        self.running = True
        threading.Thread(target=self.send_thread, daemon=True).start()
        threading.Thread(target=self.receive_thread, daemon=True).start()
        
        # Send JOIN message
        self.send_action({'type': 'JOIN', 'id': self.player_id})
        return True

    def send_action(self, action):
        """Queue an action to send to server"""
        # Throttle actions
        current_time = time.time()
        if current_time - self.last_action_time < self.action_cooldown:
            return
        self.last_action_time = current_time
        self.send_queue.put(action)

    def send_thread(self):
        """Thread for sending actions to server"""
        while self.running:
            try:
                action = self.send_queue.get(timeout=0.1)
                message = json.dumps(action) + '\n'
                self.sock.sendall(message.encode())
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Send error: {e}")
                self.running = False
                break

    def receive_thread(self):
        """Thread for receiving state updates from server"""
        buffer = b''
        while self.running:
            try:
                data = self.sock.recv(8192)
                if not data:
                    print("Server closed connection")
                    self.running = False
                    break
                
                buffer += data
                
                # Process complete JSON messages (newline-delimited)
                while b'\n' in buffer:
                    line, buffer = buffer.split(b'\n', 1)
                    if not line.strip():
                        continue
                    
                    try:
                        state = json.loads(line.decode())
                        with self.lock:
                            self.local_state = state
                    except json.JSONDecodeError as e:
                        print(f"JSON decode error: {e}")
                        
            except Exception as e:
                print(f"Receive error: {e}")
                self.running = False
                break

    def get_local_state(self):
        """Get current game state (thread-safe)"""
        with self.lock:
            return self.local_state

    def close(self):
        """Close connection"""
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
