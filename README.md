# Maze War - Distributed Multiplayer Game

Trò chơi chiến tranh mê cung phân tán nhiều người chơi theo mô hình client-server.

## Mô tả

Maze War là một trò chơi hành động nhiều người chơi, nơi các chiến binh di chuyển trong mê cung và bắn nhau để giành điểm.

### Luật chơi

1. **Mỗi người chơi điều khiển một chiến binh**
2. **Bắn đạn**: Hiển thị viên đạn bay với tốc độ gấp 4 lần tốc độ di chuyển
3. **Cooldown**: Sau khi bắn, phải đợi viên đạn đi được 4 cell mới được bắn tiếp
4. **Tốc độ xoay**: Bằng tốc độ di chuyển (1 cell)
5. **Điểm số**:
   - Bị trúng đạn: **-5 điểm** và respawn ngẫu nhiên
   - Bắn trúng đích: **+11 điểm**
   - Mỗi lần bắn: **-1 điểm**
6. **Một viên đạn chỉ trúng một mục tiêu** (người gần nhất)
7. **Hai chiến binh không thể đứng cùng một cell**
8. **Hai viên đạn có thể ở cùng cell** (không phá hủy nhau)
9. **Người chơi mới có thể tham gia bất kỳ lúc nào**

### Điều khiển

- **↑ (Mũi tên lên)**: Di chuyển/xoay lên
- **↓ (Mũi tên xuống)**: Di chuyển/xoay xuống  
- **← (Mũi tên trái)**: Di chuyển/xoay trái
- **→ (Mũi tên phải)**: Di chuyển/xoay phải
- **SPACE**: Bắn
- **Q**: Thoát

### Giao diện

- **Mê cung**: 32x16 cells với tường, chiến binh, và ô trống
- **Góc nhìn**: Nhìn từ trên cao xuống (top-down view)
- **Đồng bộ**: Màn hình cập nhật giống nhau cho tất cả người chơi
- **Bảng điểm**: Hiển thị điểm của các người chơi
- **Status bar**: Thông tin trò chơi

## Yêu cầu

- Python 3.7+
- pygame

## Cài đặt

```bash
pip install pygame
```

## Chạy trò chơi

### 1. Khởi động Server

```bash
python server.py
```

Server sẽ chạy trên `0.0.0.0:9009` (có thể kết nối từ mọi địa chỉ IP)

### 2. Khởi động Client (nhiều người chơi)

Mở nhiều terminal/command prompt và chạy:

```bash
# Player 1
python main_client.py Player1

# Player 2
python main_client.py Player2

# Player 3
python main_client.py Player3
```

Hoặc để tự động tạo tên:

```bash
python main_client.py
```

### Chơi qua mạng LAN

Nếu muốn chơi với bạn bè trên cùng mạng:

1. Trên máy server, tìm địa chỉ IP:
   ```bash
   ipconfig  # Windows
   ifconfig  # Linux/Mac
   ```

2. Sửa file `network_client.py`, thay đổi:
   ```python
   def __init__(self, host='192.168.x.x', port=9009, player_id='p1'):
   ```
   Thay `192.168.x.x` bằng IP của máy chạy server

3. Chạy client từ các máy khác nhau

## Kiến trúc

### Cấu trúc file

- `core_logic.py`: Logic trò chơi (mê cung, người chơi, đạn, va chạm)
- `server.py`: Server xử lý game loop và đồng bộ trạng thái
- `network_client.py`: Client network layer
- `main_client.py`: Client UI (Pygame)
- `test_*.py`: Unit tests

### Mô hình hoạt động

1. **Server**: 
   - Duy trì trạng thái game chính (authoritative)
   - Game loop chạy ở 30 tick/giây
   - Cập nhật vị trí đạn, kiểm tra va chạm
   - Broadcast trạng thái tới tất cả client

2. **Client**:
   - Gửi hành động (di chuyển, bắn) tới server
   - Nhận và hiển thị trạng thái game
   - Render ở 60 FPS cho mượt mà

3. **Network Protocol**:
   - TCP Socket với JSON messages
   - Newline-delimited JSON cho streaming
   - Thread riêng cho send/receive

## Tính năng kỹ thuật

- ✅ Multiplayer distributed architecture
- ✅ Real-time synchronization
- ✅ Collision detection
- ✅ Maze generation
- ✅ Bullet physics (4x speed)
- ✅ Cooldown system
- ✅ Score tracking
- ✅ Player respawn
- ✅ Join anytime during game
- ✅ Direction indicators
- ✅ Thread-safe networking

## Debug

Nếu gặp lỗi kết nối:

1. Kiểm tra firewall (mở port 9009)
2. Kiểm tra server đang chạy
3. Kiểm tra địa chỉ IP đúng
4. Xem log trên terminal
