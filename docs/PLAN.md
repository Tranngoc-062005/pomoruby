# Kế hoạch và theo dõi tiến độ — Focus Pomodoro

> Kế hoạch gốc lập ngày 07/12/2026. Khi thay đổi, **không xóa** kế hoạch gốc; ghi thay đổi vào mục 4.

## 1. Bối cảnh thời gian

Đề bài yêu cầu tự lập kế hoạch 4 tuần. Thời gian thực tế người thực hiện có là **4 ngày (07/12 – 10/12/2026)**. Vì vậy phạm vi được cắt theo MoSCoW (xem `PROJECT.md`): ưu tiên luồng chính chạy trọn; thời khóa biểu và GPA chuyển sang hướng phát triển.

Quy trình: lặp tăng dần theo ngày (mỗi ngày là một vòng ngắn: lập kế hoạch → làm → kiểm thử → ghi lại kết quả), kết thúc mỗi mốc bằng một phiên bản chạy được.

## 2. WBS / backlog và ước lượng

| Mã | Công việc | Ước lượng (giờ) | Phụ thuộc | Ngày |
|---|---|---|---|---|
| W1 | Ý tưởng, user story, yêu cầu (`PROJECT.md`) | 1.5 | — | 1 |
| W2 | Thiết kế kiến trúc, dữ liệu, API (`DESIGN.md`) | 1 | W1 | 1 |
| W3 | Kế hoạch, rủi ro (`PLAN.md`, `RISKS.md`) | 1 | W1 | 1 |
| W4 | Khởi tạo repo, cấu trúc thư mục, quy ước Git | 0.5 | — | 1 |
| W5 | Khung FastAPI, cấu hình, CSDL, model | 1.5 | W2 | 1 |
| W6 | API đăng ký/đăng nhập + kiểm thử thủ công | 1.5 | W5 | 1 |
| W7 | Đưa giao diện hiện có vào repo; kiểm tra truy cập VPS | 1 | W4 | 1 |
| W8 | API đánh giá + lộ trình + cài đặt | 1.5 | W6 | 2 |
| W9 | API phiên học | 1.5 | W6 | 2 |
| W10 | API thống kê + huy hiệu | 2 | W9 | 2 |
| W11 | Giao diện: đăng nhập, đánh giá, nối hẹn giờ/thống kê/huy hiệu với API | 4 | W8–W10 | 2 |
| W12 | API + giao diện lịch thi | 2 | W6 | 3 |
| W13 | Email nhắc (SMTP + tác vụ định kỳ) | 2 | W12 | 3 |
| W14 | Triển khai VPS (systemd + Nginx), kiểm tra từ Internet | 2.5 | W11 | 3 |
| W15 | Ca kiểm thử, chạy kiểm thử, sửa lỗi (`TEST-REPORT.md`) | 3 | W11–W14 | 4 |
| W16 | Nghiệm thu, `RELEASE.md`, README, tag `v1.0.0` | 1.5 | W15 | 4 |
| W17 | Báo cáo 20–30 trang | 5 | W16 | 4 |
| W18 | Slide, kịch bản demo, diễn tập | 2 | W16 | 4 |
| | **Tổng** | **35.5** | | |

Dự phòng: khoảng 4 giờ cho sửa lỗi phát sinh. Đường găng: W1 → W2 → W5 → W6 → W9 → W10 → W11 → W14 → W15 → W16 → W17.

## 3. Lịch theo ngày và mốc tự kiểm tra

| Ngày | Mục tiêu | Mốc kiểm tra cuối ngày | Phiên bản |
|---|---|---|---|
| 1 — 07/12 | Hồ sơ khởi tạo, khung backend, đăng nhập | Đăng ký/đăng nhập qua `/docs`; dữ liệu nằm trong CSDL; vào được VPS | — |
| 2 — 08/12 | Luồng chính chạy trọn trên máy cá nhân | Đánh giá → hẹn giờ → phiên lưu → thống kê/huy hiệu đúng | `v0.1.0` |
| 3 — 09/12 | Lịch thi, email, triển khai VPS | Link demo mở từ điện thoại; email nhắc gửi được | `v0.2.0` |
| 4 — 10/12 | Kiểm thử, nghiệm thu, báo cáo | Toàn bộ ca thử có kết quả; báo cáo + slide xong | `v1.0.0` |

## 4. Theo dõi thực tế (cập nhật cuối mỗi ngày)

| Ngày | Kế hoạch | Thực tế đã xong | Giờ kế hoạch | Giờ thực tế | Commit/tag | Kết quả kiểm chứng | Điều chỉnh |
|---|---|---|---|---|---|---|---|
| 07/12 | W1–W7 | [BẠN ĐIỀN] | 8 | [ ] | [mã commit] | [Đạt / chưa đạt] | [ ] |
| 08/12 | W8–W11 | | 9 | | | | |
| 09/12 | W12–W14 | | 6.5 | | | | |
| 10/12 | W15–W18 | | 11.5 | | | | |

## 5. Quản lý thay đổi

| Ngày | Thay đổi | Lý do | Ảnh hưởng |
|---|---|---|---|
| 07/12 | Thời khóa biểu, GPA, thông báo khi mở máy → ngoài phạm vi | Không đủ thời gian; ít liên quan mục tiêu chính | Giảm khoảng 8 giờ công |

## 6. Quy ước Git và cấu hình

- Nhánh chính: `main`. Dự án một người nên commit trực tiếp lên `main`, mỗi commit là một thay đổi có ý nghĩa.
- Tiền tố commit: `feat:` chức năng · `fix:` sửa lỗi · `docs:` tài liệu · `test:` kiểm thử · `chore:` cấu hình/khởi tạo · `refactor:` sắp xếp lại code.
- Phiên bản theo SemVer, gắn tag: `v0.1.0` (luồng chính chạy local), `v0.2.0` (đã lên VPS), `v1.0.0` (bản thuyết trình).
- Bí mật (SECRET_KEY, mật khẩu email) chỉ nằm trong `backend/.env`; repo chỉ có `backend/.env.example`.
- Môi trường: Python 3.12 cố định bằng `uv` (`backend/.python-version`, `uv.lock`); định dạng và kiểm lỗi bằng `ruff`.
- Không sửa ngày commit, không dựng commit hồi tố.
