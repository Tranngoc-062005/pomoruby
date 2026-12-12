# 🍅 Pomoruby — Cùng nhau tiến về phía trước

Web giúp sinh viên học theo phương pháp **Pomodoro**. Bài trắc nghiệm 10 câu đánh giá mức tập trung, từ đó gợi ý thời lượng phiên phù hợp từng người. Web có thêm thống kê thời gian học kèm chuỗi ngày và danh hiệu, thời gian biểu (thời khóa biểu trường, ghi chú tuần, đếm ngược ngày thi, nhắc bài tập qua email) và trang quản trị.

- **Stack:** Python 3.11+ · FastAPI · SQLAlchemy (ORM) · SQLite · HTML/CSS/JavaScript thuần · Chart.js
- **Triển khai:** Render (gói miễn phí) + Google Apps Script gửi mail, chi tiết trong `docs/RELEASE.md`
- **Tài liệu:** [PROJECT](docs/PROJECT.md) · [DESIGN](docs/DESIGN.md) · [PLAN](docs/PLAN.md) · [RISKS](docs/RISKS.md)

## Chức năng

| Nhóm | Chức năng |
|---|---|
| Tài khoản | Đăng ký có **xác nhận email bằng OTP**, đăng nhập (JWT), quên mật khẩu bằng OTP, 2 vai trò Admin / Người dùng, nút tài khoản demo |
| Trắc nghiệm | 10 câu → mức tập trung 1–5 → gợi ý phút tập trung / nghỉ ngắn / nghỉ dài |
| Thời gian tập trung | Đồng hồ 3 chế độ, nút +/− và ô nhập phút, thông báo góc phải dưới + thông báo hệ điều hành; không bấm thông báo thì tự tính **học thêm** |
| Thống kê | Biểu đồ theo ngày / tuần / tháng / năm, chuỗi ngày học, danh hiệu 🌱 Tân binh → 🛡️ Chiến binh → ⚔️ Dũng sĩ → 👑 Chiến tướng |
| Thời gian biểu | Thời khóa biểu tuần, ghi chú tuần, đếm ngược ngày thi, bài tập có đếm ngược, **email xác nhận khi thêm, nhắc trước 3 ngày, trước 24 giờ và đúng giờ hạn** |
| Cài đặt | Thời lượng mặc định, âm lượng, hình nền (mẫu / màu / ảnh từ máy), đổi mật khẩu (cần OTP), làm lại trắc nghiệm |
| Quản trị | Admin chỉ dùng trang Quản trị: tổng quan + biểu đồ, top người học, tìm kiếm & xem chi tiết người dùng, khóa/mở, đặt lại mật khẩu, đổi vai trò, xóa tài khoản, nhật ký email, gửi thông báo, chạy nhắc mail ngay |

## Cài đặt và chạy trên máy

Yêu cầu: Python ≥ 3.11 và Git.

```bash
cd backend
python -m venv venv
# Windows (PowerShell):
venv\Scripts\activate
# macOS / Linux:
# source venv/bin/activate

pip install -r requirements.txt
copy .env.example .env        # macOS/Linux: cp .env.example .env
uvicorn app.main:app --reload
```

Mở **http://127.0.0.1:8000**. Tài liệu API tự sinh ở **http://127.0.0.1:8000/docs**.

Lần chạy đầu, hệ thống tự tạo CSDL `pomoruby.db` và tài khoản demo kèm dữ liệu mẫu:

| Vai trò | Email | Mật khẩu |
|---|---|---|
| Admin | admin@pomoruby.vn | Admin@123 |
| Người dùng | user@pomoruby.vn | User@123 |

Muốn làm mới dữ liệu mẫu theo giờ hiện tại (nên chạy trước buổi demo để chuỗi ngày không bị mất):
```bash
python -m app.seed --reset
```

## Cấu hình gửi email (Gmail)

1. Bật **Xác minh 2 bước** cho tài khoản Google.
2. Vào https://myaccount.google.com/apppasswords → tạo mật khẩu ứng dụng tên `Pomoruby` → nhận chuỗi 16 ký tự.
3. Điền vào `backend/.env`:
   ```
   SMTP_USER=ban@gmail.com
   SMTP_PASSWORD=chuoi16kytu
   ```
4. Khởi động lại server. Để trống hai dòng này thì mail (kể cả mã OTP) chỉ được in ra terminal (chế độ thử).

Hệ thống quét bài tập mỗi `REMINDER_CHECK_MINUTES` phút (mặc định 1) và kiểm tra ngay khi tạo bài tập. Admin có nút **"Chạy nhắc bài tập ngay"** để demo không phải chờ.

## Kiểm thử tự động

```bash
cd backend
pytest -v
```
Có 12 ca kiểm thử API, ứng với các tiêu chí AC01–AC03, AC05–AC10 và AC13–AC18 trong `docs/PROJECT.md`.

## Cấu trúc thư mục

```
backend/app/      main.py, models.py, schemas.py, security.py, scheduler.py, mailer.py, seed.py
backend/app/routers/   auth, quiz, sessions (thống kê), schedule, settings, admin
backend/app/services/  scoring.py (chấm trắc nghiệm), streak.py (chuỗi & danh hiệu)
backend/tests/    test_api.py
frontend/         index.html, quiz.html, app.html, admin.html, css/, js/, assets/, vendor/
docs/             hồ sơ dự án
```

## Nguồn, thư viện và công cụ đã dùng

- Thư viện: FastAPI, SQLAlchemy, Uvicorn, bcrypt, PyJWT, APScheduler, python-dotenv, Chart.js 4.4.1 (đặt sẵn ở `frontend/vendor/`).
- Giao diện đồng hồ lấy cảm hứng từ Pomofocus (pomofocus.io); màn đăng nhập tham khảo bố cục E-Form của trường. Toàn bộ mã tự viết, không dùng template.
- Logo: tự vẽ bằng SVG.
- Công cụ AI: Claude (Anthropic) hỗ trợ lập tài liệu, sinh mã khởi đầu và rà soát. Sinh viên đã đọc, chạy thử, chỉnh sửa và giải thích được từng phần.

> Không commit tệp `.env` và `pomoruby.db`, vì hai tệp này chứa mật khẩu và dữ liệu thật.
