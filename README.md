# Giải cầu lông – Tính điểm & Loại trực tiếp

Ứng dụng Streamlit để nhập kết quả vòng bảng, tự động tính điểm, chọn Top 2 mỗi bảng và chạy vòng loại trực tiếp (bán kết, chung kết, tranh hạng ba). Ứng dụng hỗ trợ hiển thị logo/banner từ thư mục `assets/`.

## 1) Yêu cầu
- Python 3.9+
- pip

## 2) Cài đặt & chạy trên máy
```bash
pip install -r requirements.txt
streamlit run main.py
```

Mặc định app hiển thị:
- Logo từ `assets/logo.png` hoặc `assets/logo.jpg` (cả trường hợp đuôi kép `logo.png.png` vẫn nhận).
- Banner từ `assets/team.jpg` hoặc `assets/team.png` (đỡ lỡ tay lưu đuôi kép).

Nếu ảnh không hiển thị, xem phần “Debug thư mục assets” trong sidebar.

## 3) Cho người khác truy cập trong cùng mạng (điện thoại/laptop khác)
1. Tìm IP máy bạn (Windows PowerShell):
   ```bash
   ipconfig
   ```
   Lấy IPv4, ví dụ: `192.168.1.23`.
2. Chạy app mở cho toàn mạng:
   ```bash
   streamlit run main.py --server.address 0.0.0.0 --server.port 8501
   ```
3. Truy cập từ thiết bị khác: `http://192.168.1.23:8501`
   - Nếu không vào được: tắt VPN, cho phép Firewall, hoặc dùng cổng khác `--server.port 8502`.

## 4) Triển khai lên Streamlit Community Cloud (miễn phí)
1. Đưa mã nguồn lên GitHub (gồm `main.py`, `requirements.txt`, thư mục `assets/`).
2. Vào trang share Streamlit Cloud (`https://share.streamlit.io`), đăng nhập GitHub.
3. Chọn repo/branch/file (`main.py`) → Deploy.
4. Nhận URL dạng `https://<app>.streamlit.app` để chia sẻ.

Lưu ý: Ảnh trong `assets/` cần commit vào repo.

## 5) Triển khai PaaS khác (Heroku-like)
Bao gồm file `Procfile`:
```
web: streamlit run main.py --server.address 0.0.0.0 --server.port $PORT
```
Một số nền tảng tự thiết lập biến môi trường `PORT`. Nếu không, bạn có thể thay `$PORT` bằng số cổng cố định.

## 6) Cấu hình tùy chọn
Có kèm `.streamlit/config.toml` ví dụ để bật wide layout và đặt tiêu đề.
Bạn có thể chỉnh thêm theo nhu cầu: theme, headless, v.v.

## 7) Cấu trúc thư mục gợi ý
```
code - badmition/
├─ main.py
├─ requirements.txt
├─ Procfile
├─ .streamlit/
│  └─ config.toml
└─ assets/
   ├─ logo.png (hoặc logo.jpg, logo.png.png)
   └─ team.jpg (hoặc team.png, team.jpg.jpg)
```

## 8) Hỗ trợ
Gặp vấn đề về ảnh, mở sidebar → “Debug thư mục assets” để xem đường dẫn và danh sách file. Nếu cần, tạo issue hoặc liên hệ tác giả.


