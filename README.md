# Advanced Desktop Download Manager

**Advanced Desktop Download Manager** là một ứng dụng máy tính chuyên nghiệp được xây dựng bằng Python và PySide6, cung cấp giải pháp quản lý tải xuống toàn diện, tốc độ cao và linh hoạt. Không còn dừng lại ở mức MVP, dự án hiện đã phát triển thành một trình quản lý tải xuống mạnh mẽ, hỗ trợ nhiều nguồn giao thức và tích hợp sâu vào hệ thống.

---

## 🌟 Tính năng nổi bật

### 📥 Nhóm tính năng Download cốt lõi
- **Nhập liệu đa năng:** Hỗ trợ dán nhiều đường dẫn cùng lúc để tải hàng loạt.
- **Tải xuống song song:** Quản lý nhiều tiến trình tải tệp đồng thời, tối ưu hóa băng thông.
- **Quản lý linh hoạt:** Hỗ trợ Tạm dừng (Pause), Tiếp tục (Resume), Hủy (Cancel) và Xóa (Delete) các tác vụ.
- **Cơ chế Retry & Skip:** Tự động thử lại khi gặp lỗi mạng và bỏ qua các tệp đã tồn tại để tiết kiệm thời gian.
- **Tiến độ thời gian thực:** Theo dõi phần trăm hoàn thành và tốc độ tải xuống trực quan.
- **Lưu trữ lịch sử:** Toàn bộ thông tin tải xuống được quản lý bền vững bằng cơ sở dữ liệu SQLite.

### 🎨 Nhóm tính năng Trải nghiệm người dùng (UX)
- **Kéo & Thả (Drag & Drop):** Kéo trực tiếp URL từ trình duyệt hoặc thả file `.txt` chứa danh sách link vào ứng dụng.
- **Thông báo hệ thống:** Nhận thông báo tức thì khi một tệp tải xong hoặc xảy ra lỗi, ngay cả khi ứng dụng đang chạy ngầm.
- **Chế độ tối (Dark Mode):** Giao diện chuyên nghiệp với khả năng chuyển đổi linh hoạt giữa giao diện Sáng và Tối.

### 📂 Nhóm quản lý tệp tin
- **Tự động phân loại:** Hệ thống tự động nhận diện và sắp xếp tệp vào các danh mục: **Video, Nhạc, Tài liệu, Ảnh, Nén, Ứng dụng** dựa trên định dạng.
- **Tìm kiếm & Lọc:** Tìm nhanh tệp theo tên/URL hoặc lọc danh sách theo trạng thái (Đang tải, Hoàn thành, Lỗi...).
- **Sắp xếp thông minh:** Click vào tiêu đề cột để sắp xếp theo tên, dung lượng, ngày tạo hoặc trạng thái.

### 🌐 Nhóm tính năng Mạng & Bảo mật
- **Giới hạn tốc độ:** Kiểm soát tổng băng thông tải xuống để không ảnh hưởng đến các hoạt động mạng khác.
- **Hỗ trợ Torrent:** Tích hợp tải các liên kết Magnet và tệp `.torrent` thông qua engine `aria2c`.
- **Hỗ trợ Proxy:** Cấu hình Proxy nâng cao (HTTP, HTTPS, SOCKS5) với tính năng **Xoay vòng Proxy (Rotation)** từ danh sách file `.txt`.
- **Xác thực tài khoản:** Hỗ trợ tải từ các máy chủ yêu cầu đăng nhập (Username/Password). *Thông tin được xử lý an toàn cục bộ.*
- **Kiểm tra mã băm (Checksum):** Tự động xác minh tính toàn vẹn của tệp (MD5, SHA1) sau khi tải.

### 📅 Nhóm tự động hóa & Hệ thống
- **Hẹn giờ tải xuống:** Lập lịch để ứng dụng tự động tải vào các khung giờ mạng mạnh (ví dụ: ban đêm) và tự động tạm dừng khi hết giờ.
- **Chạy ẩn dưới khay hệ thống:** Thu nhỏ ứng dụng vào System Tray để tiếp tục tải tệp ngầm mà không gây choán chỗ thanh taskbar.

---

## 🛠 Tech Stack

- **Python 3.11+**: Ngôn ngữ lập trình chính.
- **PySide6**: Framework xây dựng giao diện người dùng (Qt for Python).
- **SQLite**: Cơ sở dữ liệu cục bộ quản lý lịch sử và cài đặt.
- **aria2c**: Engine tải xuống đa luồng cực mạnh cho Direct links và Torrents.
- **gdown**: Chuyên dụng cho các liên kết từ Google Drive.
- **QThread & Subprocess**: Xử lý đa luồng giúp UI luôn mượt mà và quản lý các worker background hiệu quả.
- **hashlib**: Thư viện xử lý kiểm tra mã băm bảo mật.

---

## 🏗 Cấu trúc dự án

```text
desktop-downloader/
├── app/
│   ├── core/           # Cấu hình, Models, Database logic
│   ├── downloaders/    # Engines tải xuống (Aria2, GDrive)
│   ├── services/       # Logic quản lý tải và tệp tin
│   ├── ui/             # Giao diện người dùng (Main, Table, Dialogs)
│   └── workers/        # QThread workers cho các tác vụ nền
├── storage/            # Nơi lưu trữ file downloads.db
├── run.py              # Điểm khởi chạy ứng dụng
├── requirements.txt    # Danh sách thư viện cần thiết
└── README.md           # Tài liệu hướng dẫn (Hiện tại)
```

---

## 🚀 Hướng dẫn cài đặt

1. **Yêu cầu hệ thống:**
   - Đã cài đặt **aria2c** và thêm vào PATH hệ thống. [Tải aria2 tại đây](https://aria2.github.io/).
   - Python 3.11 trở lên.

2. **Cài đặt môi trường:**
   ```bash
   # Tạo môi trường ảo
   python -m venv .venv
   # Kích hoạt môi trường ảo (Windows)
   .venv\Scripts\activate
   ```

3. **Cài đặt thư viện:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Chạy ứng dụng:**
   ```bash
   python run.py
   ```

---

## 📖 Cách sử dụng

1. **Thêm tác vụ:** Dán URL hoặc kéo thả file/link vào ô nhập liệu. Chọn thư mục lưu và nhấn **"Bắt đầu tải"**.
2. **Điều khiển:** Sử dụng các nút trong cột **"Thao tác"** để Tạm dừng, Tiếp tục hoặc Xóa job.
3. **Cài đặt nâng cao:** Nhấn nút **"Cài đặt"** để cấu hình giới hạn tốc độ, Proxy, xác thực tài khoản và hẹn giờ.
4. **Xác thực Server:** Nếu máy chủ yêu cầu đăng nhập, hãy nhập tài khoản trong tab **"Mạng & Tài khoản"** trước khi bắt đầu tải.

---

## 🔍 Giải thích cơ chế

- **Pause vs Cancel vs Delete:**
  - `Pause`: Dừng tạm thời, giữ file tạm để tải tiếp.
  - `Cancel`: Dừng hẳn job, giữ lại file trên đĩa nhưng chuyển trạng thái thành "Đã hủy".
  - `Delete`: Xóa bản ghi khỏi lịch sử, tùy chọn xóa file vật lý trên máy.
- **Scheduler:** Kiểm tra thời gian hệ thống mỗi 30 giây để tự động kích hoạt hoặc tạm dừng các job đang hoạt động.
- **Proxy Rotation:** Nếu bạn nhập danh sách Proxy trong cài đặt, mỗi job tải mới sẽ được gán ngẫu nhiên một Proxy để tránh bị giới hạn IP.

---

## 🛡 Ghi chú bảo mật & Kỹ thuật

- **Bảo mật:** Thông tin xác thực (Passwords, Proxy credentials) chỉ được lưu trữ cục bộ trong file cấu hình/DB của bạn. Ứng dụng không thực hiện bất kỳ hành vi upload dữ liệu cá nhân nào lên máy chủ bên ngoài.
- **Kỹ thuật:** Ứng dụng sử dụng kiến trúc **Producer-Consumer** với QThread để đảm bảo UI không bao giờ bị đơ (freeze). Các worker subprocess được cleanup kỹ lưỡng để tránh lỗi treo luồng (`QThread: Destroyed while thread is still running`).

---

## 🛣 Roadmap tương lai

- [ ] Hỗ trợ phiên bản Portable (không cần cài đặt).
- [ ] Tính năng tự động cập nhật (Auto-updater).
- [ ] Hệ thống Plugin cho các trang web yêu cầu API riêng.
- [ ] Đồng bộ hóa trạng thái tải lên Cloud.
- [ ] Hỗ trợ nhiều cấu hình người dùng (User profiles).

---