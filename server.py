import socket
import threading
import json
import time
from core_logic import GameState, Player, Direction

class GameServer:
    def __init__(self, host='0.0.0.0', port=9009):
        self.host = host
        self.port = port
        self.game = GameState()
        self.clients = {}  # player_id -> connection
        self.running = False
        self.lock = threading.Lock()
        self.tick_rate = 30  # 30 ticks per second
        self.bullet_speed_multiplier = 4  # Bullets move 4x faster than players

    def start(self):
        self.running = True
        # Start game loop thread
        threading.Thread(target=self.game_loop, daemon=True).start()
        
        # Start server socket
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen()
        server_socket.settimeout(0.5)
        print(f"Server is running on {self.host}:{self.port}")
        
        try:
            while self.running:
                try:
                    conn, addr = server_socket.accept()
                    print(f"New connection from {addr}")
                    threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True).start()
                except socket.timeout:
                    continue
        finally:
            server_socket.close()

    def stop(self):
        self.running = False
    
    def game_loop(self):
        """Main game loop - updates bullets and broadcasts state"""
        tick_interval = 1.0 / self.tick_rate
        bullet_tick_counter = 0
        
        while self.running:
            start_time = time.time()
            
            with self.lock:
                # Update bullets every tick (they move faster)
                self.game.update_bullets()
            
            # Broadcast state to all clients
            self.broadcast_state()
            
            # Sleep to maintain tick rate
            elapsed = time.time() - start_time
            sleep_time = max(0, tick_interval - elapsed)
            time.sleep(sleep_time)

    def handle_client(self, conn, addr):
        """Handle client connection - receive commands"""
        player_id = None
        buffer = b''
        
        try:
            while self.running:
                data = conn.recv(4096)
                if not data:
                    break
                
                buffer += data
                
                # Process complete JSON messages
                while b'\n' in buffer:
                    line, buffer = buffer.split(b'\n', 1)
                    if not line.strip():
                        continue
                    
                    try:
                        msg = json.loads(line.decode())
                        response = self.process_message(msg)
                        
                        # Track player_id for cleanup
                        if msg.get('type') == 'JOIN':
                            player_id = msg.get('id')
                            with self.lock:
                                self.clients[player_id] = conn
                        
                    except json.JSONDecodeError:
                        pass
        finally:
            # Remove player on disconnect
            if player_id:
                with self.lock:
                    if player_id in self.clients:
                        del self.clients[player_id]
                    if player_id in self.game.players:
                        del self.game.players[player_id]
                print(f"Player {player_id} disconnected")
            try:
                conn.close()
            except:
                pass

    def broadcast_state(self):
        """Send current game state to all connected clients"""
        with self.lock:
            state = self.serialize_state()
        
        state_json = json.dumps(state) + '\n'
        state_bytes = state_json.encode()
        
        # Send to all clients
        disconnected = []
        for player_id, conn in list(self.clients.items()):
            try:
                conn.sendall(state_bytes)
            except Exception as e:
                disconnected.append(player_id)
        
        # Clean up disconnected clients
        for player_id in disconnected:
            if player_id in self.clients:
                del self.clients[player_id]
            if player_id in self.game.players:
                del self.game.players[player_id]

    def process_message(self, msg):
        """Process incoming message from client"""
        msg_type = msg.get('type')
        player_id = msg.get('id')
        
        with self.lock:
            if msg_type == 'JOIN':
                if player_id and player_id not in self.game.players:
                    player = Player(player_id, 0, 0, Direction.RIGHT)
                    try:
                        self.game.add_player(player)
                        print(f"Player {player_id} joined the game at ({player.x}, {player.y})")
                    except Exception as e:
                        print(f"Error adding player {player_id}: {e}")
                return self.serialize_state()
            
            elif msg_type == 'MOVE':
                dir_str = msg.get('dir')
                if player_id and dir_str:
                    direction = Direction[dir_str]
                    self.game.move_player(player_id, direction)
                return {}
            
            elif msg_type == 'SHOOT':
                if player_id:
                    bullet = self.game.shoot_bullet(player_id)
                    if bullet:
                        print(f"Player {player_id} fired a bullet")
                return {}
        
        return {}

    def serialize_state(self):
        """Serialize current game state to JSON-compatible dict"""
        return {
            'players': [
                {
                    'id': p.player_id,
                    'x': p.x,
                    'y': p.y,
                    'direction': p.direction.name,
                    'score': p.score,
                    'alive': p.alive
                }
                for p in self.game.players.values()
            ],
            'bullets': [
                {
                    'x': b.x,
                    'y': b.y,
                    'direction': b.direction.name,
                    'owner': b.owner_id
                }
                for b in self.game.bullets if b.active
            ],
            'grid': [[cell.name for cell in row] for row in self.game.grid]
        }


if __name__ == "__main__":
    server = GameServer()
    try:
        server.start()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.stop()
