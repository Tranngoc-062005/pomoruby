# Focus Pomodoro

Web học tập theo phương pháp Pomodoro, **cá nhân hóa theo mức tập trung** của từng người: đánh giá ban đầu → gợi ý lộ trình (ví dụ 10/3 cho người mới, 25/5 tiêu chuẩn) → học theo phiên có mục tiêu và tự đánh giá → thống kê, huy hiệu, lịch thi đếm ngược, email nhắc nhở.

Dự án cá nhân cuối kỳ CSE3045 — Trần Hồng Ngọc.

## Chức năng

- Đăng ký / đăng nhập
- Bài đánh giá mức tập trung và lộ trình Pomodoro *(đang làm)*
- Hẹn giờ Pomodoro, lưu phiên học *(đang làm)*
- Thống kê, huy hiệu *(đang làm)*
- Lịch thi đếm ngược, email nhắc *(dự kiến)*

## Công nghệ

HTML/CSS/JavaScript · FastAPI · SQLAlchemy · SQLite · Nginx + systemd trên VPS · uv · ruff

## Chạy trên máy cá nhân

Cần cài [uv](https://docs.astral.sh/uv/). uv sẽ tự tải Python 3.12.

```bash
cd backend
uv sync
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
# Sửa SECRET_KEY trong .env thành chuỗi ngẫu nhiên:
uv run python -c "import secrets; print(secrets.token_hex(32))"
uv run uvicorn app.main:app --reload
```

- Giao diện: http://127.0.0.1:8000
- Tài liệu API: http://127.0.0.1:8000/docs

## Hồ sơ dự án

| Tài liệu | Nội dung |
|---|---|
| [docs/PROJECT.md](docs/PROJECT.md) | Ý tưởng, user story, yêu cầu, tiêu chí chấp nhận |
| [docs/DESIGN.md](docs/DESIGN.md) | Kiến trúc, dữ liệu, API |
| [docs/PLAN.md](docs/PLAN.md) | WBS, lịch, theo dõi tiến độ, quy ước Git |
| [docs/RISKS.md](docs/RISKS.md) | Sổ rủi ro |

## Demo

[Cập nhật link VPS sau khi triển khai]
