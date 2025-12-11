import unittest
import threading
import socket
import json
import time
from core_logic import GameState, Player, Direction
from server import GameServer

class TestGameServerIntegration(unittest.TestCase):
    def setUp(self):
        # Start server in background thread
        self.server = GameServer(host='127.0.0.1', port=9009)
        self.server_thread = threading.Thread(target=self.server.start, daemon=True)
        self.server_thread.start()
        time.sleep(0.5)  # Wait for server to start

    def tearDown(self):
        self.server.stop()
        self.server_thread.join(timeout=1)

    def send_action(self, action):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(('127.0.0.1', 9009))
            s.sendall(json.dumps(action).encode())
            data = s.recv(4096)
            return json.loads(data.decode())

    def test_move_action_updates_state(self):
        # Join as player p1
        join_msg = {'type': 'JOIN', 'id': 'p1'}
        state = self.send_action(join_msg)
        self.assertIn('players', state)
        # Move p1 to the right
        move_msg = {'type': 'MOVE', 'id': 'p1', 'dir': 'RIGHT'}
        state = self.send_action(move_msg)
        p1 = next(p for p in state['players'] if p['id'] == 'p1')
        self.assertEqual(p1['x'], 1)
        self.assertEqual(p1['y'], 0)

    def test_shoot_action_and_broadcast(self):
        # Join as player p2
        join_msg = {'type': 'JOIN', 'id': 'p2'}
        state = self.send_action(join_msg)
        # Shoot
        shoot_msg = {'type': 'SHOOT', 'id': 'p2'}
        state = self.send_action(shoot_msg)
        self.assertIn('bullets', state)
        self.assertTrue(any(b['owner'] == 'p2' for b in state['bullets']))

if __name__ == "__main__":
    unittest.main()
