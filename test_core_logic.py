import unittest
from core_logic import GameState, Player, CellType, Direction

class TestGameCoreLogic(unittest.TestCase):
        def test_respawn_facing_wall_auto_change_direction(self):
            # Đặt tường ở (1,0), respawn tại (0,0) hướng RIGHT (mặt vào tường)
            self.game.grid[0][1] = CellType.WALL
            player = Player(x=0, y=0, direction=Direction.RIGHT)
            self.game.add_player(player)
            # Giả lập bị bắn chết và respawn
            self.game.respawn_player(player)
            # Sau respawn, nếu hướng quay vào tường thì phải đổi hướng khác
            dx, dy = 1, 0  # RIGHT
            new_x = player.x + dx
            new_y = player.y + dy
            self.assertTrue(0 <= player.x < self.game.width)
            self.assertTrue(0 <= player.y < self.game.height)
            # Hướng mới không được quay vào tường
            self.assertFalse(self.game.grid[new_y][new_x] == CellType.WALL)
    def setUp(self):
        self.game = GameState(width=32, height=16)

    def test_initialize_map_success(self):
        # Map should be initialized with correct size and all cells empty
        self.assertEqual(self.game.width, 32)
        self.assertEqual(self.game.height, 16)
        for y in range(16):
            for x in range(32):
                self.assertEqual(self.game.grid[y][x], CellType.EMPTY)

    def test_players_cannot_occupy_same_cell(self):
        # Add first player
        player1 = Player(x=5, y=5, direction=Direction.UP)
        self.game.add_player(player1)
        # Add second player at same position should raise error
        player2 = Player(x=5, y=5, direction=Direction.DOWN)
        with self.assertRaises(ValueError):
            self.game.add_player(player2)

    def test_player_cannot_move_out_of_bounds(self):
        # Place player at the edge
        player = Player(x=0, y=0, direction=Direction.LEFT)
        self.game.add_player(player)
        # Try to move left (out of bounds)
        moved = self.game.move_player(player, Direction.LEFT)
        self.assertFalse(moved)
        self.assertEqual((player.x, player.y), (0, 0))
        # Try to move up (out of bounds)
        moved = self.game.move_player(player, Direction.UP)
        self.assertFalse(moved)
        self.assertEqual((player.x, player.y), (0, 0))
        # Place player at bottom-right corner
        player2 = Player(x=31, y=15, direction=Direction.RIGHT)
        self.game.add_player(player2)
        moved = self.game.move_player(player2, Direction.RIGHT)
        self.assertFalse(moved)
        self.assertEqual((player2.x, player2.y), (31, 15))
        moved = self.game.move_player(player2, Direction.DOWN)
        self.assertFalse(moved)
        self.assertEqual((player2.x, player2.y), (31, 15))

        def test_player_move_into_wall(self):
            # Đặt tường tại (1,0)
            self.game.grid[0][1] = CellType.WALL
            player = Player(x=0, y=0, direction=Direction.RIGHT)
            self.game.add_player(player)
            moved = self.game.move_player(player, Direction.RIGHT)
            self.assertFalse(moved)
            self.assertEqual((player.x, player.y), (0, 0))

        def test_bullet_moves_correct_speed(self):
            # Thêm người chơi và bắn đạn
            player = Player(x=2, y=2, direction=Direction.RIGHT)
            self.game.add_player(player)
            bullet = self.game.shoot_bullet(player)
            # Đạn bắt đầu tại (2,2), đi sang phải
            self.assertEqual((bullet.x, bullet.y), (2, 2))
            # Đạn di chuyển 1 lần phải đi 4 ô
            self.game.update_bullets()  # 1 tick
            self.assertEqual((bullet.x, bullet.y), (6, 2))

        def test_bullet_score_logic(self):
            # Thêm 2 người chơi
            shooter = Player(x=0, y=0, direction=Direction.RIGHT)
            target = Player(x=4, y=0, direction=Direction.UP)
            self.game.add_player(shooter)
            self.game.add_player(target)
            shooter.score = 0
            target.score = 10
            bullet = self.game.shoot_bullet(shooter)
            # Đạn sẽ trúng target sau 1 tick
            self.game.update_bullets()
            # Kiểm tra điểm số
            self.assertEqual(shooter.score, 10)  # +11 -1
            self.assertEqual(target.score, 5)    # -5
            self.assertFalse(target.alive)       # bị bắn chết

if __name__ == "__main__":
    unittest.main()
