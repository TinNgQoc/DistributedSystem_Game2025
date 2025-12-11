# Quick Start Guide - Maze War Game

## Bắt đầu nhanh (Quick Start)

### Bước 1: Cài đặt pygame

```bash
pip install pygame
```

### Bước 2: Chạy Server

**Windows:**
- Double-click `start_server.bat`

**Hoặc dùng command line:**
```bash
python server.py
```

Bạn sẽ thấy:
```
Server is running on 0.0.0.0:9009
```

### Bước 3: Chạy Client (nhiều người chơi)

**Windows:**
- Double-click `start_client.bat` (nhiều lần cho nhiều người chơi)
- Nhập tên người chơi khi được hỏi

**Hoặc dùng command line:**

Mở nhiều terminal/command prompt:

```bash
# Terminal 1
python main_client.py Player1

# Terminal 2  
python main_client.py Player2

# Terminal 3
python main_client.py Player3
```

### Bước 4: Chơi!

**Điều khiển:**
- Arrow keys (↑↓←→): Di chuyển/Xoay hướng
- SPACE: Bắn
- Q: Thoát

**Mục tiêu:**
- Bắn trúng đối thủ: +11 điểm
- Tránh bị bắn: -5 điểm mỗi lần trúng đạn
- Mỗi lần bắn: -1 điểm

---

## Chi tiết kỹ thuật

### Cấu trúc mạng

```
┌─────────────┐
│   Server    │ ←→ Game State (Authoritative)
│  (Port 9009)│
└──────┬──────┘
       │
       ├─────→ Client 1 (Player1)
       ├─────→ Client 2 (Player2)  
       └─────→ Client 3 (Player3)
```

### Game Loop

**Server-side (30 tick/s):**
1. Nhận input từ clients
2. Cập nhật vị trí đạn
3. Kiểm tra va chạm
4. Cập nhật điểm số
5. Broadcast state tới tất cả clients

**Client-side (60 FPS):**
1. Gửi input tới server
2. Nhận state từ server
3. Render game state

### Bullet Mechanics

- Tốc độ: 4x tốc độ người chơi
- Cooldown: Đợi 4 cells sau mỗi lần bắn
- Chỉ trúng 1 mục tiêu (người gần nhất)
- Hai đạn có thể ở cùng vị trí

### Maze Layout

```
32 columns x 16 rows
┌─────────────────────────┐
│ # : Tường (Wall)        │
│ ○ : Người chơi (Player) │
│ • : Đạn (Bullet)        │
│   : Ô trống (Empty)     │
└─────────────────────────┘
```

---

## Troubleshooting

### Server không khởi động được

**Lỗi:** `Address already in use`
- **Giải pháp:** Đóng server cũ hoặc đổi port trong `server.py`

### Client không kết nối được

**Kiểm tra:**
1. Server đã chạy chưa?
2. Firewall có chặn port 9009 không?
3. Địa chỉ IP đúng chưa? (mặc định: localhost/127.0.0.1)

### Pygame không cài được

```bash
# Windows
python -m pip install pygame

# Nếu lỗi, thử:
python -m pip install --upgrade pip
python -m pip install pygame
```

### Game lag/chậm

- Kiểm tra kết nối mạng
- Giảm số người chơi
- Đóng các ứng dụng khác

---

## Tips & Tricks

### Chiến thuật chơi

1. **Dùng tường làm chỗ ẩn**: Đứng sau tường để tránh đạn
2. **Bắn có tính toán**: Mỗi lần bắn -1 điểm, đừng spam
3. **Di chuyển liên tục**: Mục tiêu di động khó bắn hơn
4. **Kiểm soát giữa map**: Vị trí trung tâm cho nhiều lựa chọn
5. **Tránh góc tường**: Dễ bị kẹt

### Chơi qua Internet

1. Server cần public IP hoặc port forwarding
2. Sửa `network_client.py`:
   ```python
   def __init__(self, host='YOUR_PUBLIC_IP', port=9009, ...):
   ```
3. Mở port 9009 trên router và firewall

### Customize

**Thay đổi kích thước map:**
[core_logic.py](core_logic.py#L52)
```python
class GameState:
    def __init__(self, width=32, height=16):
```

**Thay đổi tốc độ game:**
[server.py](server.py#L15)
```python
self.tick_rate = 30  # Tăng/giảm tốc độ
```

**Thay đổi màu sắc:**
[main_client.py](main_client.py#L14)
```python
PLAYER_COLORS = [(255, 50, 50), ...]
```

---

## Advanced: Chạy nhiều server

Để chạy nhiều game cùng lúc:

```bash
# Server 1
python server.py  # Port 9009

# Server 2 (sửa port trong code trước)
# Trong server.py: self.port = 9010
python server.py

# Client kết nối tới server 2
# Trong network_client.py: port=9010
python main_client.py
```

---

## Support

Nếu gặp vấn đề:
1. Kiểm tra README.md
2. Xem log trên terminal/command prompt
3. Đảm bảo Python version >= 3.7
4. Đảm bảo pygame đã cài đặt: `pip list | grep pygame`

Good luck và have fun! 🎮
