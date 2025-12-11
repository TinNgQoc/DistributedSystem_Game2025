# Maze War - Visual Guide

## Game Screen Layout

```
┌────────────────────────────────────────────────────────────┐
│                    MAZE AREA (32x16)                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ #### ####    ####       ####    ####                 │  │
│  │ #                                    #   ####        │  │
│  │ #    ○₁→           •→                #               │  │
│  │      Player1     Bullet              #               │  │
│  │ ####      ####                 ####  #   ####        │  │
│  │                                                       │  │
│  │      ####            ○₂↑                   ####      │  │
│  │                     Player2                          │  │
│  │ #         ####                       ####            │  │
│  │ #                  ○₃←                               │  │
│  │ #   ####          Player3      ####                  │  │
│  │                                                       │  │
│  │ #### ####    ####       ####    ####      ####       │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                            │
├────────────────────────────────────────────────────────────┤
│  HUD & STATUS AREA                                         │
│                                                            │
│  Player: Player1                                           │
│  SCOREBOARD: Player1: 15  Player2: 8  Player3: 12         │
│  Controls: Arrow Keys = Move/Rotate | SPACE = Shoot       │
│  Players: 3 | Bullets: 2                                   │
└────────────────────────────────────────────────────────────┘
```

## Legend

```
#        = Wall (solid black)
○        = Player (colored circle)
•        = Bullet (bright yellow/orange)
→↑←↓     = Direction indicator (white triangle)
(empty)  = Walkable space
```

## Player Visual

```
    ↑               Player facing UP
    │
  ┌─●─┐
  │   │
  └───┘

  ┌───┐
  │   │  ←─●     Player facing LEFT
  └───┘

  ┌───┐
  │   │
  └─●─┘ →         Player facing RIGHT
    │
    ↓
```

Each player is shown as:
- Colored circle (different color per player)
- White directional arrow/triangle
- Name label below

## Bullet Visual

```
  ●→     Bullet traveling right
  ●←     Bullet traveling left
  ●↑     Bullet traveling up
  ●↓     Bullet traveling down
```

Bullets are:
- Small bright orange/yellow circles
- Move 4x faster than players
- Disappear on hit or wall collision

## Example Game Scenarios

### Scenario 1: Direct Shot

```
Before:                    After:
Player1  →    Player2      Player1  → •→  Player2
   ○₁            ○₂           ○₁         ○₂

Action: Player1 shoots
Result: Bullet flies toward Player2
```

### Scenario 2: Wall Blocking

```
#######
   ○₁  →
#######

Action: Player1 tries to shoot right
Result: Bullet hits wall immediately
```

### Scenario 3: Hit and Respawn

```
Before:                         After (Player2 hit):
 ○₁  →  •→  ○₂                 ○₁              ○₂ (respawned)
Player1     Player2            15 pts          3 pts (-5)
10 pts      8 pts                              (new position)

Player1 gains: +11 -1 = +10 (total: 20 → 15 after shot cost)
Player2 loses: -5 (total: 8 → 3)
```

## Controls Visualization

```
┌─────────────────────────────────────┐
│         KEYBOARD CONTROLS           │
├─────────────────────────────────────┤
│                                     │
│            ↑ UP                     │
│            │                        │
│     ← LEFT ┼ RIGHT →                │
│            │                        │
│            ↓ DOWN                   │
│                                     │
│  [SPACE] = SHOOT                    │
│  [Q]     = QUIT                     │
│                                     │
└─────────────────────────────────────┘
```

## Maze Generation Example

```
32 columns x 16 rows

████████████████████████████████
█                              █
█  ███   ███     ███   ███     █
█  ███   ███     ███   ███     █
█                              █
█     ███     ███     ███      █
█     ███     ███     ███      █
█                              █
█  ███   ███     ███   ███     █
█  ███   ███     ███   ███     █
█                              █
█     ███     ███     ███      █
█     ███     ███     ███      █
█                              █
████████████████████████████████
```

Features:
- Border walls on all sides
- Regular wall patterns (creates maze structure)
- Open spaces for movement
- Multiple paths between areas

## Gameplay Flow Diagram

```
┌────────────────────────────────────────────────────────┐
│                   PLAYER JOINS                         │
└───────────────────┬────────────────────────────────────┘
                    │
                    ▼
          ┌─────────────────┐
          │  Spawn at       │
          │  Random Position│
          │  Random Direction│
          └────────┬─────────┘
                   │
           ┌───────▼────────┐
           │   GAME LOOP    │◄─────────────┐
           └───────┬────────┘              │
                   │                       │
        ┌──────────┴──────────┐            │
        │                     │            │
        ▼                     ▼            │
  ┌──────────┐         ┌──────────┐       │
  │  MOVE    │         │  SHOOT   │       │
  │  Player  │         │  Bullet  │       │
  └────┬─────┘         └────┬─────┘       │
       │                    │             │
       ▼                    ▼             │
  ┌──────────┐         ┌──────────┐      │
  │ Check    │         │ Check    │      │
  │ Collision│         │ Cooldown │      │
  └────┬─────┘         └────┬─────┘      │
       │                    │             │
       │                    ▼             │
       │              ┌──────────┐        │
       │              │ Create   │        │
       │              │ Bullet   │        │
       │              └────┬─────┘        │
       │                   │              │
       └───────────┬───────┘              │
                   │                      │
                   ▼                      │
            ┌──────────────┐              │
            │ Update State │              │
            └──────┬───────┘              │
                   │                      │
                   ▼                      │
           ┌──────────────┐               │
           │  Broadcast   │               │
           │  to Clients  │               │
           └──────┬───────┘               │
                  │                       │
                  └───────────────────────┘
```

## Score Calculation Examples

### Example 1: Successful Hit

```
Initial:
  Player A: 10 points
  Player B: 15 points

Action: Player A shoots and hits Player B

Calculation:
  Player A: 10 - 1 (shoot) + 11 (hit) = 20 points
  Player B: 15 - 5 (got hit) = 10 points

Final:
  Player A: 20 points ✓
  Player B: 10 points (respawned)
```

### Example 2: Miss Shot

```
Initial:
  Player A: 10 points

Action: Player A shoots but misses (bullet hits wall)

Calculation:
  Player A: 10 - 1 (shoot) = 9 points

Final:
  Player A: 9 points
```

### Example 3: Multi-hit Game

```
Round 1: A shoots B
  A: 0 → -1 + 11 = 10
  B: 0 → -5 = -5

Round 2: B shoots A (revenge!)
  B: -5 → -6 + 11 = 0
  A: 10 → 5 = 5

Round 3: A misses
  A: 5 → 4

Round 4: B shoots A again
  B: 0 → -1 + 11 = 10
  A: 4 → -1 = -1

Final Scores:
  B: 10 points (Winner!)
  A: -1 points
```

## Network Architecture Diagram

```
                    ┌──────────────────┐
                    │   GAME SERVER    │
                    │  (Port 9009)     │
                    │                  │
                    │  ┌────────────┐  │
                    │  │ Game State │  │
                    │  │  - Players │  │
                    │  │  - Bullets │  │
                    │  │  - Maze    │  │
                    │  └────────────┘  │
                    │                  │
                    │  Game Loop (30Hz)│
                    └─────┬──────┬─────┘
                          │      │
            ┌─────────────┘      └─────────────┐
            │                                   │
            ▼                                   ▼
    ┌───────────────┐                  ┌───────────────┐
    │  CLIENT 1     │                  │  CLIENT 2     │
    │  (Player1)    │                  │  (Player2)    │
    │               │                  │               │
    │  ┌─────────┐  │                  │  ┌─────────┐  │
    │  │ Pygame  │  │                  │  │ Pygame  │  │
    │  │   UI    │  │                  │  │   UI    │  │
    │  └─────────┘  │                  │  └─────────┘  │
    │               │                  │               │
    │  Input(60fps) │                  │  Input(60fps) │
    └───────────────┘                  └───────────────┘
           ▲                                   ▲
           │                                   │
           └───────────┐       ┌───────────────┘
                       │       │
                  ┌────▼───────▼────┐
                  │   CLIENT 3      │
                  │   (Player3)     │
                  │                 │
                  │   ┌─────────┐   │
                  │   │ Pygame  │   │
                  │   │   UI    │   │
                  │   └─────────┘   │
                  │                 │
                  │  Input(60fps)   │
                  └─────────────────┘

Message Flow:
  Client → Server:  {"type": "MOVE", "id": "Player1", "dir": "UP"}
  Server → Clients: {"players": [...], "bullets": [...], "grid": [...]}
```

## Color Scheme

```
Players:
  Player 1: Red      ●
  Player 2: Blue     ●
  Player 3: Green    ●
  Player 4: Yellow   ●
  (cycles for more players)

Bullets:  Bright Orange/Yellow  •

Walls:    Dark Gray/Black      ▓

Empty:    Light Gray           ░

Grid:     Light lines          ┊

HUD:      Dark Background      ■
```

## Tips & Tricks Visual Guide

### 1. Use Walls as Cover
```
     ○ (you)
████████
        •→  (enemy bullet misses)
     ○ (enemy)
```

### 2. Corner Advantage
```
████████
█      ○ (you in corner - bad!)
█     
█  ○ (enemy) •→  
████████
Hard to escape!
```

### 3. Center Control
```
     ○           ○
        
        ○YOU     
                    
     ○           ○
Multiple escape routes!
```

### 4. Predictive Shooting
```
Before:        Player moving right →
  ○you  


After:   Shoot ahead
  ○you  →  •→  •→  ○enemy
                   (will hit!)
```

---

## Summary

This visual guide shows:
- ✅ Game screen layout
- ✅ Visual representations of entities
- ✅ Control scheme
- ✅ Gameplay scenarios
- ✅ Score calculations
- ✅ Network architecture
- ✅ Strategy tips

Use this guide to quickly understand how the game looks and works!
