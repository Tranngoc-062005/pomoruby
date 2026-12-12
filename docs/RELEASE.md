# RELEASE — Bàn giao và triển khai Pomoruby v1.0

## 1. Phiên bản
- Tag Git: `v1.0` (bản thuyết trình ngày 12/12/2026)
- Nội dung: tài khoản có OTP, trắc nghiệm, đồng hồ Pomodoro + học thêm, thống kê/chuỗi/danh hiệu, thời gian biểu theo tuần, email nhắc (khi thêm, 3 ngày, 24 giờ, đến hạn), cài đặt, quản trị.
- Chưa có: tiện ích Chrome (hướng phát triển).

## 2. Chạy trên máy (cách demo chính)
```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # điền SMTP_USER / SMTP_PASSWORD
python -m app.seed --reset  # làm mới dữ liệu demo trước buổi trình bày
uvicorn app.main:app --reload
```
Mở http://127.0.0.1:8000 · Tài khoản demo: `admin@pomoruby.vn / Admin@123`, `user@pomoruby.vn / User@123`.

## 3. Triển khai lên VPS VJU vLab
1. Đặt block trên VJU vLab Portal, bấm lấy quyền truy cập khi block bắt đầu; dán khối cấu hình SSH do portal cấp vào PowerShell; `ssh bcse-kit`; kiểm tra `whoami`, `hostname`.
2. Lấy mã nguồn:
   ```
   git clone https://github.com/<tài-khoản>/pomoruby.git && cd pomoruby/backend
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env && nano .env   # SECRET_KEY mới, SMTP_USER, SMTP_PASSWORD
   ```
3. Chạy thử: `uvicorn app.main:app --host 127.0.0.1 --port 8000` → `curl http://127.0.0.1:8000/api/health`.
4. Chạy nền khi đóng SSH: `nohup uvicorn app.main:app --host 127.0.0.1 --port 8000 > ~/pomoruby.log 2>&1 &`
5. Nginx chuyển tiếp (nếu có quyền sudo), trong khối `server` của site:
   ```
   location / { proxy_pass http://127.0.0.1:8000; proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr; }
   ```
   `sudo nginx -t && sudo systemctl reload nginx`
6. Kiểm tra từ thiết bị khác qua địa chỉ công khai theo hướng dẫn deploy của học phần.

> Không ghi mật khẩu block, mã phiên SSH, mật khẩu SMTP vào repo hay ảnh nộp.

## 4. Trạng thái triển khai
| Mục | Trạng thái |
|---|---|
| Chạy trên máy cá nhân | Đạt |
| Triển khai VPS | _(cập nhật: địa chỉ, thời điểm, ảnh chụp — hoặc lý do chưa triển khai)_ |

## 5. Rủi ro còn lại
- Block VPS 6 giờ: web dừng khi hết block → demo chính trên laptop.
- Email phụ thuộc Gmail App Password và máy chủ chạy liên tục.
