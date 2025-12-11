import pygame
import sys
import math
from network_client import NetworkClient

# Configuration
CELL_SIZE = 32
GRID_WIDTH = 32
GRID_HEIGHT = 16
SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT + 120  # HUD area

# Colors
PLAYER_COLORS = [
    (255, 50, 50),    # Red
    (50, 150, 255),   # Blue
    (50, 255, 50),    # Green
    (255, 255, 50),   # Yellow
    (255, 128, 255),  # Pink
    (128, 255, 255),  # Cyan
    (255, 128, 0),    # Orange
    (128, 255, 128),  # Light green
]
BULLET_COLOR = (255, 200, 0)
WALL_COLOR = (40, 40, 40)
EMPTY_COLOR = (220, 220, 220)
GRID_LINE_COLOR = (180, 180, 180)
HUD_BG = (30, 30, 30)
TEXT_COLOR = (255, 255, 255)

# Initialize Pygame
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Maze War - Distributed Multiplayer Game")
font = pygame.font.SysFont('Arial', 18)
small_font = pygame.font.SysFont('Arial', 14)
clock = pygame.time.Clock()

# Get player ID from command line or default
player_id = sys.argv[1] if len(sys.argv) > 1 else f"Player{hash(str(id(object()))) % 1000}"

# Connect to server
client = NetworkClient(player_id=player_id)
if not client.connect():
    print("Failed to connect to server!")
    sys.exit(1)

console_log = []
last_keys = set()

def draw_grid(state):
    """Draw the maze, players, and bullets"""
    # Draw grid cells
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            color = EMPTY_COLOR
            
            if state and 'grid' in state:
                cell = state['grid'][y][x]
                if cell == 'WALL':
                    color = WALL_COLOR
                else:
                    color = EMPTY_COLOR
            
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, GRID_LINE_COLOR, rect, 1)
    
    # Draw players with direction indicators
    if state and 'players' in state:
        for idx, p in enumerate(state['players']):
            if not p.get('alive', True):
                continue
            
            px, py = p['x'], p['y']
            color = PLAYER_COLORS[idx % len(PLAYER_COLORS)]
            center_x = px * CELL_SIZE + CELL_SIZE // 2
            center_y = py * CELL_SIZE + CELL_SIZE // 2
            
            # Draw player circle
            pygame.draw.circle(screen, color, (center_x, center_y), CELL_SIZE // 3)
            pygame.draw.circle(screen, (0, 0, 0), (center_x, center_y), CELL_SIZE // 3, 2)
            
            # Draw direction indicator (triangle/arrow)
            direction = p.get('direction', 'RIGHT')
            arrow_length = CELL_SIZE // 3
            
            if direction == 'UP':
                points = [
                    (center_x, center_y - arrow_length),
                    (center_x - 6, center_y - 4),
                    (center_x + 6, center_y - 4)
                ]
            elif direction == 'DOWN':
                points = [
                    (center_x, center_y + arrow_length),
                    (center_x - 6, center_y + 4),
                    (center_x + 6, center_y + 4)
                ]
            elif direction == 'LEFT':
                points = [
                    (center_x - arrow_length, center_y),
                    (center_x - 4, center_y - 6),
                    (center_x - 4, center_y + 6)
                ]
            else:  # RIGHT
                points = [
                    (center_x + arrow_length, center_y),
                    (center_x + 4, center_y - 6),
                    (center_x + 4, center_y + 6)
                ]
            
            pygame.draw.polygon(screen, (255, 255, 255), points)
            
            # Draw player name below
            name_surf = small_font.render(p['id'][:6], True, color)
            screen.blit(name_surf, (px * CELL_SIZE + 2, py * CELL_SIZE + CELL_SIZE - 16))
    
    # Draw bullets
    if state and 'bullets' in state:
        for b in state['bullets']:
            bx, by = b['x'], b['y']
            center_x = bx * CELL_SIZE + CELL_SIZE // 2
            center_y = by * CELL_SIZE + CELL_SIZE // 2
            
            # Draw bullet as bright circle
            pygame.draw.circle(screen, BULLET_COLOR, (center_x, center_y), 6)
            pygame.draw.circle(screen, (255, 255, 255), (center_x, center_y), 6, 2)


def draw_hud(state):
    """Draw HUD with scores and status"""
    hud_y = GRID_HEIGHT * CELL_SIZE
    hud_height = SCREEN_HEIGHT - hud_y
    
    # HUD background
    pygame.draw.rect(screen, HUD_BG, (0, hud_y, SCREEN_WIDTH, hud_height))
    pygame.draw.line(screen, (100, 100, 100), (0, hud_y), (SCREEN_WIDTH, hud_y), 2)
    
    # Title
    title_surf = font.render(f"Player: {player_id}", True, (100, 200, 255))
    screen.blit(title_surf, (10, hud_y + 5))
    
    # Scoreboard
    if state and 'players' in state:
        sorted_players = sorted(state['players'], key=lambda p: p.get('score', 0), reverse=True)
        
        score_y = hud_y + 30
        score_text = "SCOREBOARD: "
        for idx, p in enumerate(sorted_players[:5]):  # Top 5 players
            color = PLAYER_COLORS[state['players'].index(p) % len(PLAYER_COLORS)]
            score_text += f"{p['id'][:8]}: {p['score']}  "
        
        score_surf = font.render(score_text, True, TEXT_COLOR)
        screen.blit(score_surf, (10, score_y))
    
    # Controls
    controls_y = hud_y + 60
    controls_surf = small_font.render("Controls: Arrow Keys = Move/Rotate | SPACE = Shoot | Q = Quit", True, (180, 180, 180))
    screen.blit(controls_surf, (10, controls_y))
    
    # Status
    status_y = hud_y + 80
    status_text = f"Players: {len(state['players']) if state and 'players' in state else 0}"
    if state and 'bullets' in state:
        status_text += f" | Bullets: {len(state['bullets'])}"
    status_surf = small_font.render(status_text, True, (180, 180, 180))
    screen.blit(status_surf, (10, status_y))


def handle_input():
    """Handle keyboard input"""
    global last_keys
    
    keys = pygame.key.get_pressed()
    current_keys = set()
    
    # Detect key presses (not just holds)
    if keys[pygame.K_UP]:
        current_keys.add('UP')
        if 'UP' not in last_keys:
            client.send_action({'type': 'MOVE', 'id': player_id, 'dir': 'UP'})
    
    if keys[pygame.K_DOWN]:
        current_keys.add('DOWN')
        if 'DOWN' not in last_keys:
            client.send_action({'type': 'MOVE', 'id': player_id, 'dir': 'DOWN'})
    
    if keys[pygame.K_LEFT]:
        current_keys.add('LEFT')
        if 'LEFT' not in last_keys:
            client.send_action({'type': 'MOVE', 'id': player_id, 'dir': 'LEFT'})
    
    if keys[pygame.K_RIGHT]:
        current_keys.add('RIGHT')
        if 'RIGHT' not in last_keys:
            client.send_action({'type': 'MOVE', 'id': player_id, 'dir': 'RIGHT'})
    
    if keys[pygame.K_SPACE]:
        current_keys.add('SPACE')
        if 'SPACE' not in last_keys:
            client.send_action({'type': 'SHOOT', 'id': player_id})
    
    if keys[pygame.K_q]:
        return False  # Signal to quit
    
    last_keys = current_keys
    return True


def main_loop():
    """Main game loop"""
    running = True
    
    while running:
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # Handle input
        if not handle_input():
            running = False
        
        # Get current state
        state = client.get_local_state()
        
        # Render
        screen.fill((0, 0, 0))
        
        if state:
            draw_grid(state)
            draw_hud(state)
        else:
            # Waiting for server
            waiting_surf = font.render("Connecting to server...", True, TEXT_COLOR)
            screen.blit(waiting_surf, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2))
        
        pygame.display.flip()
        clock.tick(60)  # 60 FPS for smooth rendering
    
    # Cleanup
    client.close()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    try:
        main_loop()
    except KeyboardInterrupt:
        print("\nClient shutting down...")
        client.close()
        pygame.quit()
        sys.exit()
