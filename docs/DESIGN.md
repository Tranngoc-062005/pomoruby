# DESIGN — Thiết kế phần mềm Pomoruby

> Cập nhật: 11/12/2026

## 1. Stack và lý do chọn

| Lớp | Công nghệ | Lý do |
|---|---|---|
| Giao diện | HTML + CSS + JavaScript thuần (fetch API) | Đã học ở phần nền tảng Web; không cần build, nhẹ, dễ giải thích |
| Biểu đồ | Chart.js (CDN) | Vẽ biểu đồ cột thống kê nhanh |
| Backend / API | Python 3.11+, **FastAPI**, Uvicorn | Stack của môn (Bài 8 — REST API với FastAPI); tự sinh tài liệu API ở `/docs` |
| ORM / CSDL | **SQLAlchemy 2** + **SQLite** | ORM đã học (Buổi 5); SQLite là một tệp duy nhất, không phải cài máy chủ CSDL, đủ cho quy mô cá nhân |
| Xác thực | bcrypt + JWT (PyJWT) | Không lưu mật khẩu gốc; token dùng chung cho web và tiện ích Chrome |
| Lịch chạy nền | APScheduler | Quét bài tập mỗi 10 phút để gửi email nhắc |
| Email | smtplib + Gmail SMTP (App Password) | Miễn phí, có sẵn trong thư viện chuẩn Python |
| Triển khai | VPS (Ubuntu) + systemd + Nginx (reverse proxy) | VPS được cấp trong môn |
| Tiện ích | Chrome Extension Manifest V3 | Chuẩn hiện tại của Chrome |

## 2. Kiến trúc

```
┌─────────────────────┐        ┌──────────────────────┐
│ Trình duyệt (web)   │        │ Chrome Extension     │
│ HTML/CSS/JS         │        │ popup + service      │
│ Notification API    │        │ worker (alarms)      │
└─────────┬───────────┘        └──────────┬───────────┘
          │  HTTPS, JSON, Bearer JWT       │
          ▼                                ▼
┌──────────────────────────────────────────────────────┐
│ Nginx (VPS)  → reverse proxy → Uvicorn :8000          │
├──────────────────────────────────────────────────────┤
│ FastAPI app                                           │
│  routers: auth · quiz · sessions · stats · schedule   │
│           settings · admin                            │
│  services: scoring (điểm tập trung), streak (chuỗi)   │
│  scheduler (APScheduler) ──► mailer (Gmail SMTP) ───► Email người dùng
│  StaticFiles: phục vụ thư mục frontend/               │
├──────────────────────────────────────────────────────┤
│ SQLAlchemy ORM → SQLite (pomoruby.db)                 │
└──────────────────────────────────────────────────────┘
```

**Trách nhiệm từng thành phần**

| Thành phần | Trách nhiệm |
|---|---|
| `frontend/*.html` | Hiển thị, bắt sự kiện, gọi API; đồng hồ chạy phía trình duyệt |
| `backend/app/routers/*` | Nhận request, kiểm tra quyền, trả JSON |
| `backend/app/services/*` | Nghiệp vụ thuần: tính điểm trắc nghiệm, chuỗi, danh hiệu |
| `backend/app/models.py` | Định nghĩa bảng (ORM) |
| `backend/app/scheduler.py` | Việc định kỳ: gửi email nhắc |
| `extension/` | Popup đồng hồ mini, đồng bộ phiên qua API |

## 3. Cấu trúc thư mục

```
pomoruby/
├── backend/
│   ├── app/
│   │   ├── main.py          # tạo app, gắn router, static, scheduler
│   │   ├── config.py        # đọc .env
│   │   ├── database.py      # engine, SessionLocal
│   │   ├── models.py        # ORM
│   │   ├── schemas.py       # Pydantic
│   │   ├── security.py      # bcrypt, JWT, get_current_user
│   │   ├── mailer.py
│   │   ├── scheduler.py
│   │   ├── seed.py          # tạo tài khoản demo + dữ liệu mẫu
│   │   ├── services/  scoring.py, streak.py
│   │   └── routers/   auth.py, quiz.py, sessions.py, stats.py, schedule.py, settings.py, admin.py
│   ├── tests/               # pytest
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html  quiz.html  app.html  admin.html
│   ├── css/style.css
│   ├── js/ api.js, auth.js, quiz.js, timer.js, stats.js, schedule.js, settings.js, admin.js
│   └── assets/ logo.svg, sounds/, backgrounds/
├── extension/  manifest.json, popup.html, popup.js, background.js, icons/
├── docs/       PROJECT.md, DESIGN.md, PLAN.md, RISKS.md, TEST-REPORT.md, RELEASE.md
└── README.md
```

## 4. Thiết kế dữ liệu

```
users ──1:N── focus_sessions
  │  ──1:N── quiz_results
  │  ──1:N── timetable_entries
  │  ──1:N── week_notes
  │  ──1:N── exams
  │  ──1:N── assignments
  └──1:1── (cột cài đặt nằm ngay trong users)
```

| Bảng | Cột chính |
|---|---|
| **users** | id, full_name, email (unique), password_hash, role (`admin`/`user`), is_active, email_verified, focus_level (1–5, null = chưa làm), focus_min, short_break_min, long_break_min, volume (0–100), background, created_at |
| **quiz_results** | id, user_id, answers (JSON 10 số), score (1–5), created_at |
| **focus_sessions** | id, user_id, mode (`focus`/`short`/`long`), planned_min, actual_sec, extra_sec, started_at, ended_at, source (`web`/`extension`) |
| **timetable_entries** | id, user_id, weekday (0=T2…6=CN), period (`sang`/`chieu`/`toi`), subject, code, lesson_range ("Tiết 1-3"), time_range ("07:00–09:30"), room, teacher |
| **mail_logs** | id, to, subject, ok, created_at – nhật ký email cho trang quản trị |
| **otp_codes** | id, email, purpose (`register`/`change_password`/`reset_password`), code_hash (SHA-256), expires_at, attempts, used |
| **timetable_overrides** | id, user_id, entry_id, week_start (thứ Hai), status (`normal`/`nghi`/`online`), note; unique(entry_id, week_start) – thay đổi riêng một tuần |
| **week_notes** | id, user_id, week_start (date, thứ Hai), content; unique(user_id, week_start) |
| **exams** | id, user_id, subject, exam_at (datetime), room, note |
| **assignments** | id, user_id, title, content, due_at (datetime), done (bool), reminded_3d (bool), reminded_1d (bool), reminded_due (bool), created_at |

Chỉ phiên `mode = focus` được cộng vào thống kê. Thời gian lưu theo giờ Việt Nam (Asia/Ho_Chi_Minh).

## 5. Quy tắc chấm điểm tập trung

10 câu, mỗi câu chọn 1–5 (1 = Hoàn toàn không đúng … 5 = Hoàn toàn đúng). Câu đánh dấu **(đảo)** quy đổi `6 − x`.

1. Tôi có thể ngồi học liên tục 30 phút mà không cầm điện thoại.
2. Tôi thường bị phân tâm bởi thông báo mạng xã hội khi đang học. **(đảo)**
3. Khi bắt đầu học, tôi vào việc ngay, không trì hoãn lâu.
4. Tôi hay nghĩ sang chuyện khác khi đang đọc tài liệu. **(đảo)**
5. Tôi hoàn thành bài tập trước hạn thay vì sát giờ.
6. Tôi thấy mệt và mất tập trung chỉ sau khoảng 15 phút học. **(đảo)**
7. Tôi có góc học tập yên tĩnh, ít bị làm phiền.
8. Tôi thường làm nhiều việc cùng lúc (vừa học vừa xem video, nhắn tin). **(đảo)**
9. Tôi nhớ được ý chính sau khi học xong một buổi.
10. Tôi ngủ đủ giấc và ít buồn ngủ khi học.

`điểm = làm tròn(trung bình 10 câu sau quy đổi)` → mức 1–5.

| Mức | Ý nghĩa | Tập trung | Nghỉ ngắn | Nghỉ dài (sau 4 phiên) |
|---|---|---|---|---|
| 1 | Rất khó tập trung | 10 phút | 5 phút | 15 phút |
| 2 | Khó tập trung | 15 phút | 5 phút | 15 phút |
| 3 | Trung bình | 20 phút | 5 phút | 15 phút |
| 4 | Khá tốt | 25 phút | 5 phút | 15 phút |
| 5 | Rất tốt | 40 phút | 10 phút | 20 phút |

## 6. Chuỗi ngày học và danh hiệu

- **Ngày hợp lệ:** tổng phút tập trung trong ngày ≥ 25.
- **Chuỗi hiện tại:** số ngày hợp lệ liên tiếp tính lùi từ hôm nay (hoặc hôm qua nếu hôm nay chưa đủ).
- **Mất chuỗi:** nếu quá 24 giờ kể từ lúc kết thúc phiên tập trung gần nhất mà không có phiên mới → chuỗi = 0.
- **Danh hiệu** (xét theo chuỗi hiện tại, *mọi ngày đã kết thúc trong chuỗi* đều đạt số giờ tối thiểu; hôm nay đang diễn ra nên chỉ cần ≥ 25 phút):

| Danh hiệu | Điều kiện |
|---|---|
| 🌱 Tân binh | Chuỗi ≥ 1 ngày |
| 🛡️ Chiến binh | Chuỗi ≥ 3 ngày, mỗi ngày ≥ 1 giờ |
| ⚔️ Dũng sĩ | Chuỗi ≥ 7 ngày, mỗi ngày ≥ 2 giờ |
| 👑 Chiến tướng | Chuỗi ≥ 10 ngày, mỗi ngày ≥ 3 giờ |

## 7. Thiết kế API (REST, tiền tố `/api`)

| Method | Đường dẫn | Mô tả | Quyền |
|---|---|---|---|
| POST | `/auth/register` | Đăng ký → gửi OTP xác nhận email | Khách |
| POST | `/auth/verify` · `/auth/resend` | Nhập OTP → kích hoạt + trả token · Gửi lại mã | Khách |
| POST | `/auth/forgot` · `/auth/reset` | Quên mật khẩu: gửi OTP · đặt lại bằng OTP | Khách |
| POST | `/auth/login` | Đăng nhập → trả token | Khách |
| GET | `/auth/me` | Thông tin + cài đặt người dùng | User |
| GET | `/quiz/questions` | 10 câu hỏi | User |
| POST | `/quiz/submit` | Nộp `{answers:[10 số]}` → điểm + gợi ý | User |
| POST | `/quiz/apply` | Áp dụng gợi ý vào cài đặt | User |
| POST | `/sessions` | Lưu phiên `{mode, planned_min, actual_sec, extra_sec, started_at, source}` | User |
| GET | `/stats?range=day\|week\|month\|year` | Dữ liệu biểu đồ + tổng | User |
| GET | `/stats/streak` | Chuỗi, danh hiệu, trạng thái | User |
| GET/POST | `/timetable` | Danh sách / thêm buổi học | User |
| PUT/DELETE | `/timetable/{id}` | Sửa / xóa | Chủ sở hữu |
| GET | `/timetable?week=YYYY-MM-DD` | Lịch cố định kèm trạng thái của tuần đó | User |
| PUT | `/timetable/{id}/week/{week_start}` | Đánh dấu nghỉ / online / ghi chú cho riêng tuần | Chủ sở hữu |
| GET/PUT | `/notes/{week_start}` | Đọc / lưu ghi chú tuần | User |
| GET/POST | `/exams` · DELETE `/exams/{id}` | Kỳ thi | Chủ sở hữu |
| GET/POST | `/assignments` · PUT/DELETE `/assignments/{id}` | Bài tập | Chủ sở hữu |
| PUT | `/settings` | Cập nhật thời lượng, âm lượng, hình nền | User |
| POST | `/settings/password/otp` | Gửi OTP đổi mật khẩu về email | User |
| PUT | `/settings/password` | Đổi mật khẩu `{old, new, code}` | User |
| GET | `/admin/users?q=` · `/admin/users/{id}` | Danh sách (tìm kiếm) · chi tiết người dùng | Admin |
| GET | `/admin/activity` · `/admin/top` | Hoạt động 14 ngày · top 5 người học 7 ngày | Admin |
| PUT/POST/DELETE | `/admin/users/{id}/role` · `/reset-password` · `/admin/users/{id}` | Đổi vai trò · đặt lại mật khẩu · xóa | Admin |
| GET/POST | `/admin/mails` · `/admin/broadcast` | Nhật ký email · gửi thông báo toàn hệ thống | Admin |
| PUT | `/admin/users/{id}/toggle` | Khóa / mở | Admin |
| GET | `/admin/overview` | Số người dùng, tổng giờ học, số phiên | Admin |

Lỗi trả `{"detail": "..."}` với mã 400 (dữ liệu sai), 401 (chưa đăng nhập), 403 (không đủ quyền), 404 (không có hoặc không phải của bạn).

## 8. Thiết kế giao diện

| Trang | Nội dung |
|---|---|
| `index.html` | Thẻ giữa màn hình: logo đồng hồ đỏ, "Đăng nhập", dòng "Cùng nhau tiến về phía trước", ô Email, Mật khẩu (hiện/ẩn), "Quên mật khẩu?", nút đỏ **Đăng nhập**, dòng "Tài khoản demo" với 2 nút **Admin** · **Người dùng**, liên kết "Chưa có tài khoản? Đăng ký" |
| `quiz.html` | 10 câu, thanh tiến độ, nút Nộp → màn kết quả (mức, mô tả, gợi ý 3 thời lượng, nút **Áp dụng và bắt đầu**) |
| `app.html` | Thanh trên: logo + 4 tab + tên người dùng + Đăng xuất. Tab **Thời gian tập trung**: khung đỏ kiểu Pomofocus (Tập trung / Nghỉ ngắn / Nghỉ dài, số lớn 25:00, nút **BẮT ĐẦU**, nút −/+ và ô nhập phút, đếm phiên #n). Tab **Thống kê**: chuyển Ngày/Tuần/Tháng/Năm, biểu đồ cột, thẻ chuỗi + danh hiệu. Tab **Thời gian biểu**: lưới tuần (cột Thứ 2–CN, hàng Sáng/Chiều/Tối) như mẫu, ô ghi chú tuần, danh sách kỳ thi + đếm ngược, danh sách bài tập + đếm ngược. Tab **Cài đặt** |
| `admin.html` | Thẻ tổng quan + bảng người dùng có nút Khóa/Mở |
| Thông báo | Hộp nổi góc phải dưới: "⏰ Hết giờ tập trung! Bấm để bắt đầu nghỉ", hiện thêm "+02:15 học thêm" |

Màu chủ đạo: đỏ `#BA4949` (chế độ Tập trung), xanh ngọc `#38858A` (Nghỉ ngắn), xanh dương `#397097` (Nghỉ dài), nút chính đỏ `#D32F2F`.

## 9. Luồng xử lý quan trọng

**Hết giờ tập trung (web):**
1. `timer.js` lưu `endAt = Date.now() + phút×60000` và kiểm tra mỗi 250 ms.
2. Khi `Date.now() ≥ endAt`: phát âm thanh, hiện hộp thông báo, gọi `new Notification(...)` và chuyển sang trạng thái `overtime`.
3. Trong lúc `overtime`, màn hình hiển thị `+mm:ss`.
4. Người dùng bấm hộp thông báo hoặc thông báo hệ điều hành (`window.focus()`) → `POST /api/sessions` với `actual_sec = planned + extra` → chuyển sang chế độ nghỉ và tự chạy.
5. Nếu người dùng đóng tab khi đang `overtime` → sự kiện `pagehide` gửi phiên bằng `navigator.sendBeacon`.

**Email nhắc (server):** cứ 1 phút APScheduler chạy (và chạy ngay sau khi tạo/sửa bài tập) `check_reminders()`. Hàm lấy các bài tập `done = false` có `due_at > now`. Nếu `due_at − now ≤ 3 ngày` và `reminded_3d = false` → gửi mail và đặt `reminded_3d = true`. Nếu `≤ 24 giờ` và `reminded_1d = false` → gửi mail và đặt `reminded_1d = true`. (Bài tạo khi chỉ còn dưới 24 giờ sẽ chỉ nhận mail 24 giờ, đồng thời đặt luôn `reminded_3d = true` để không gửi mail 3 ngày muộn.)

## 10. Triển khai

VPS Ubuntu → clone repo → `python -m venv venv` → `pip install -r requirements.txt` → tạo `.env` → `python -m app.seed` → dịch vụ systemd chạy `uvicorn app.main:app --host 127.0.0.1 --port 8000` → Nginx chuyển cổng 80 về 8000. Chi tiết ở README (viết ở Bước 4).
