# Thiết kế phần mềm — Focus Pomodoro

> Cập nhật: 07/12/2026

## 1. Kiến trúc

```
Trình duyệt (HTML/CSS/JS)
        │  HTTPS — https://<VPS>.bcse-vju.com
        ▼
Nginx (VPS) ── reverse proxy ──► Uvicorn + FastAPI (127.0.0.1:8000, chạy bằng systemd)
                                   ├─ /api/...   → routers (auth, assessment, sessions, stats, exams)
                                   ├─ /          → phục vụ thư mục frontend/
                                   ├─ SQLAlchemy ORM → SQLite (backend/focus.db)
                                   └─ Tác vụ định kỳ → SMTP (gửi email nhắc)
```

| Thành phần | Trách nhiệm |
|---|---|
| Giao diện (`frontend/`) | Hiển thị, đếm giờ ở phía trình duyệt, gọi API bằng `fetch`, giữ token trong `localStorage` |
| API FastAPI (`backend/app/routers/`) | Kiểm tra đăng nhập, kiểm tra dữ liệu, xử lý nghiệp vụ (chấm điểm, thống kê, huy hiệu) |
| ORM (`backend/app/models.py`) | Ánh xạ class ↔ bảng, sinh câu SQL có tham số (tránh SQL injection) |
| SQLite | Lưu dữ liệu bền vững trong một file |
| Nginx | Nhận HTTPS từ Internet, chuyển tiếp về Uvicorn |
| systemd | Giữ dịch vụ luôn chạy, tự khởi động lại khi lỗi hoặc khi VPS khởi động lại |

**Lý do chọn stack:** đúng stack đã học (HTML/JS, FastAPI, ORM, Nginx, VPS). FastAPI tự sinh tài liệu API (`/docs`) giúp kiểm thử nhanh. SQLite không cần cài máy chủ CSDL riêng, phù hợp dự án một người trong 4 ngày; nhờ ORM, có thể đổi sang PostgreSQL bằng cách đổi `DATABASE_URL`. FastAPI phục vụ luôn giao diện nên giao diện và API cùng địa chỉ, không phải cấu hình CORS.

## 2. Thiết kế dữ liệu

```
users 1──n assessments
users 1──n focus_sessions
users 1──n exams
users 1──n user_badges   (duy nhất theo user_id + badge_code)
```

| Bảng | Cột chính |
|---|---|
| `users` | id, email (duy nhất), password_hash, display_name, focus_level, focus_minutes, short_break_minutes, long_break_minutes, sessions_before_long_break, daily_goal_minutes, email_reminders, created_at |
| `assessments` | id, user_id, answers (JSON), goal, score, level, created_at |
| `focus_sessions` | id, user_id, goal, planned_minutes, actual_minutes, completed, rating, distractions, started_at, ended_at |
| `exams` | id, user_id, subject, exam_type, exam_at, location, reminded_3d, reminded_1d, created_at |
| `user_badges` | id, user_id, badge_code, earned_at |

Thời gian hệ thống lưu theo UTC; `exam_at` lưu theo giờ Việt Nam do người dùng nhập.

## 3. API

| Method | Đường dẫn | Mô tả | Cần đăng nhập |
|---|---|---|---|
| GET | `/api/health` | Kiểm tra dịch vụ | Không |
| POST | `/api/auth/register` | Đăng ký → 201 | Không |
| POST | `/api/auth/login` | Đăng nhập → token | Không |
| GET | `/api/auth/me` | Thông tin và lộ trình hiện tại | Có |
| GET | `/api/assessment/questions` | Danh sách câu hỏi đánh giá | Không |
| POST | `/api/assessment` | Nộp câu trả lời → mức + lộ trình | Có |
| PATCH | `/api/users/me/settings` | Tự chỉnh thời lượng, mục tiêu, bật/tắt email | Có |
| POST | `/api/sessions` | Bắt đầu phiên → 201 | Có |
| PATCH | `/api/sessions/{id}` | Kết thúc phiên (phút, hoàn thành, sao, xao nhãng) | Có |
| GET | `/api/stats/week?offset=0` | Thống kê tuần | Có |
| GET | `/api/badges` | Danh sách huy hiệu và tiến độ | Có |
| GET/POST | `/api/exams` | Xem / thêm kỳ thi | Có |
| PATCH/DELETE | `/api/exams/{id}` | Sửa / xóa kỳ thi | Có |

Mã lỗi: 401 chưa đăng nhập, 404 không tìm thấy (kể cả khi tài nguyên thuộc người khác), 409 email trùng, 422 dữ liệu sai.

## 4. Quy tắc nghiệp vụ: đánh giá và lộ trình

Bài đánh giá gồm 7 câu tính điểm (mỗi câu 0–3, tổng 0–21) và 1 câu mục tiêu không tính điểm:

1. Ngồi học liên tục được bao lâu thì mất tập trung?
2. Kiểm tra điện thoại bao nhiêu lần mỗi giờ khi học?
3. Có hay trì hoãn trước khi bắt đầu học?
4. Chỗ học có yên tĩnh không?
5. Có hay đang học thì chuyển sang việc khác?
6. Ngủ có đủ giấc, học có hay buồn ngủ?
7. Học xong một buổi thấy mệt đến mức nào?
8. Mục tiêu chính: ôn thi / bài tập / đọc sách / học kỹ năng (không tính điểm)

| Mức | Điểm | Tập trung / nghỉ ngắn | Nghỉ dài |
|---|---|---|---|
| 1 Khởi động | 0–4 | 10 / 3 phút | 10 phút sau 4 phiên |
| 2 Làm quen | 5–8 | 15 / 4 | 12 phút |
| 3 Tiêu chuẩn | 9–13 | 25 / 5 | 15 phút |
| 4 Vững vàng | 14–17 | 40 / 8 | 20 phút |
| 5 Tập trung sâu | 18–21 | 50 / 10 | 25 phút |

Bộ câu hỏi do người thực hiện tự soạn để gợi ý, không phải công cụ đánh giá tâm lý chuẩn hóa.

## 5. Giao diện chính

Đăng ký/Đăng nhập → Bài đánh giá (bỏ qua được) → Kết quả lộ trình → Trang chính gồm các tab: Hẹn giờ · Thống kê · Huy hiệu · Lịch thi · Cài đặt.

### Định hướng giao diện (cập nhật 07/12/2026)

- Phong cách: sáng, sạch, bố cục kiểu trang web thương mại hiện đại — thanh menu trên cùng, khối banner lớn, nút bo tròn, thẻ (card) có bóng nhẹ.
- Màu chủ đạo: đỏ cà chua (nút chính, điểm nhấn), trắng (nền), xanh lá (trạng thái hoàn thành, nút phụ).
- Logo: quả cà chua — gắn với tên phương pháp Pomodoro (tiếng Ý nghĩa là "cà chua").
- Tham khảo bố cục: trang mẫu website thương mại điện tử (chỉ tham khảo cách sắp xếp, không dùng lại hình ảnh hay thương hiệu).
