import random
from enum import Enum

class CellType(Enum):
    EMPTY = 0
    WALL = 1
    PLAYER = 2

class Direction(Enum):
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3
    
    def get_delta(self):
        """Return dx, dy for this direction"""
        if self == Direction.UP:
            return 0, -1
        elif self == Direction.DOWN:
            return 0, 1
        elif self == Direction.LEFT:
            return -1, 0
        elif self == Direction.RIGHT:
            return 1, 0
        return 0, 0

class Player:
    def __init__(self, player_id, x, y, direction, score=0, alive=True):
        self.player_id = player_id
        self.x = x
        self.y = y
        self.direction = direction
        self.score = score
        self.alive = alive


class Bullet:
    def __init__(self, x, y, direction, owner_id):
        self.x = x
        self.y = y
        self.direction = direction
        self.owner_id = owner_id  # Player ID
        self.active = True
        self.cells_traveled = 0  # Track cells traveled

class GameState:
    def __init__(self, width=32, height=16):
        self.width = width
        self.height = height
        self.grid = [[CellType.EMPTY for _ in range(width)] for _ in range(height)]
        self.players = {}  # player_id -> Player
        self.bullets = []
        self.player_bullet_cooldown = {}  # player_id: cells since last shot
        self._generate_maze()

    def _generate_maze(self):
        """Generate a maze with walls"""
        # Border walls
        for x in range(self.width):
            self.grid[0][x] = CellType.WALL
            self.grid[self.height - 1][x] = CellType.WALL
        for y in range(self.height):
            self.grid[y][0] = CellType.WALL
            self.grid[y][self.width - 1] = CellType.WALL
        
        # Internal walls to create maze
        for y in range(2, self.height - 2, 3):
            for x in range(2, self.width - 2, 4):
                # Create vertical walls
                self.grid[y][x] = CellType.WALL
                self.grid[y + 1][x] = CellType.WALL
                # Random horizontal connections
                if random.random() > 0.5 and x + 2 < self.width - 1:
                    self.grid[y][x + 1] = CellType.WALL
        
        # Add some random wall blocks
        for _ in range(20):
            x = random.randint(2, self.width - 3)
            y = random.randint(2, self.height - 3)
            self.grid[y][x] = CellType.WALL

    def add_player(self, player):
        """Add a player at a random empty position"""
        # Find empty cells
        empty_cells = []
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.grid[y][x] == CellType.EMPTY:
                    # Check no other player there
                    occupied = False
                    for p in self.players.values():
                        if p.x == x and p.y == y:
                            occupied = True
                            break
                    if not occupied:
                        empty_cells.append((x, y))
        
        if not empty_cells:
            raise ValueError("No empty cells available")
        
        # Random position
        x, y = random.choice(empty_cells)
        player.x = x
        player.y = y
        
        # Random direction that doesn't face wall
        directions = [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]
        random.shuffle(directions)
        for direction in directions:
            dx, dy = direction.get_delta()
            tx, ty = x + dx, y + dy
            if 0 <= tx < self.width and 0 <= ty < self.height and self.grid[ty][tx] != CellType.WALL:
                player.direction = direction
                break
        
        self.players[player.player_id] = player
        self.player_bullet_cooldown[player.player_id] = 4  # allow shoot immediately

    def rotate_player(self, player_id, direction):
        """Change player direction (rotation speed = movement speed)"""
        if player_id not in self.players:
            return False
        player = self.players[player_id]
        player.direction = direction
        return True

    def move_player(self, player_id, direction=None):
        """Move player forward in current or specified direction"""
        if player_id not in self.players:
            return False
        
        player = self.players[player_id]
        
        # If direction specified, rotate first
        if direction is not None:
            player.direction = direction
        
        dx, dy = player.direction.get_delta()
        new_x = player.x + dx
        new_y = player.y + dy
        
        # Check bounds
        if not (0 <= new_x < self.width and 0 <= new_y < self.height):
            return False
        # Check wall
        if self.grid[new_y][new_x] == CellType.WALL:
            return False
        # Check if cell is occupied by another player
        for p in self.players.values():
            if p.player_id != player_id and p.x == new_x and p.y == new_y:
                return False
        # Move player
        player.x = new_x
        player.y = new_y
        return True

    def shoot_bullet(self, player_id):
        """Shoot a bullet (if cooldown allows)"""
        if player_id not in self.players:
            return None
        
        player = self.players[player_id]
        
        # Cooldown: must wait until bullet travels 4 cells (since last shot)
        if self.player_bullet_cooldown.get(player_id, 4) < 4:
            return None
        
        # Spawn bullet at player's current position (will move on next update)
        bullet_x = player.x
        bullet_y = player.y
        
        bullet = Bullet(bullet_x, bullet_y, player.direction, player_id)
        self.bullets.append(bullet)
        self.player_bullet_cooldown[player_id] = 0
        player.score -= 1  # -1 point per shot
        return bullet

    def update_bullets(self):
        """Update all bullets - move 1 cell (called more frequently than player moves)"""
        for bullet in list(self.bullets):
            if not bullet.active:
                continue
            
            # Move bullet one cell
            dx, dy = bullet.direction.get_delta()
            new_x = bullet.x + dx
            new_y = bullet.y + dy
            
            # Check bounds
            if not (0 <= new_x < self.width and 0 <= new_y < self.height):
                bullet.active = False
                continue
            
            # Check wall
            if self.grid[new_y][new_x] == CellType.WALL:
                bullet.active = False
                continue
            
            # Check hit - only hits first player in path
            hit_player_id = None
            for player_id, player in self.players.items():
                if player.alive and player.x == new_x and player.y == new_y:
                    hit_player_id = player_id
                    break
            
            if hit_player_id:
                # Hit occurred
                hit_player = self.players[hit_player_id]
                owner = self.players.get(bullet.owner_id)
                
                hit_player.score -= 5  # -5 for being hit
                if owner and owner.player_id != hit_player_id:  # Don't score for self-hit
                    owner.score += 11  # +11 for hitting target
                
                # Respawn hit player
                self.respawn_player(hit_player_id)
                bullet.active = False
                continue
            
            # Move bullet
            bullet.x = new_x
            bullet.y = new_y
            bullet.cells_traveled += 1
        
        # Remove inactive bullets
        self.bullets = [b for b in self.bullets if b.active]
        
        # Update cooldowns
        for player_id in self.player_bullet_cooldown.keys():
            if self.player_bullet_cooldown[player_id] < 4:
                self.player_bullet_cooldown[player_id] += 1

    def respawn_player(self, player_id):
        """Respawn player at random empty position with valid direction"""
        if player_id not in self.players:
            return
        
        player = self.players[player_id]
        
        # Find empty cells
        empty_cells = []
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.grid[y][x] != CellType.WALL:
                    # Check no other player there
                    occupied = False
                    for p in self.players.values():
                        if p.player_id != player_id and p.x == x and p.y == y:
                            occupied = True
                            break
                    if not occupied:
                        empty_cells.append((x, y))
        
        if not empty_cells:
            player.alive = False
            return
        
        # Random position
        new_x, new_y = random.choice(empty_cells)
        
        # Random direction that doesn't face wall immediately
        directions = [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]
        random.shuffle(directions)
        valid_direction = Direction.RIGHT  # fallback
        
        for direction in directions:
            dx, dy = direction.get_delta()
            tx, ty = new_x + dx, new_y + dy
            if 0 <= tx < self.width and 0 <= ty < self.height and self.grid[ty][tx] != CellType.WALL:
                valid_direction = direction
                break
        
        player.x = new_x
        player.y = new_y
        player.direction = valid_direction
        player.alive = True
