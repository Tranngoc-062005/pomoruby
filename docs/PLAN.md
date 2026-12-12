# PLAN — Kế hoạch và theo dõi

> Kế hoạch ban đầu lập ngày 11/12/2026. Không xóa kế hoạch ban đầu; ghi thay đổi ở mục 4.

## 1. Bối cảnh lịch

Thời gian thực tế còn lại để làm: **2 ngày (11/12 – 12/12/2026)**, ít hơn khung 4 tuần trong hướng dẫn. Vì vậy kế hoạch chia theo **khối nửa ngày**, ưu tiên luồng cốt lõi (P1) trước rồi mới đến P2/P3. Nộp và thuyết trình vào ngày thi theo lịch thi của học phần.

## 2. WBS / Backlog

| ID | Hạng mục | Story/FR | Ưu tiên | Ước lượng (giờ) | Phụ thuộc |
|---|---|---|---|---|---|
| 1 | **Khởi tạo** | | | | |
| 1.1 | Brainstorm, PROJECT.md, DESIGN.md, PLAN.md, RISKS.md | — | P1 | 1.5 | — |
| 1.2 | Tạo repo, cấu trúc thư mục, venv, .gitignore | — | P1 | 0.5 | 1.1 |
| 2 | **Backend lõi** | | | | |
| 2.1 | config, database, models, seed tài khoản demo | — | P1 | 1 | 1.2 |
| 2.2 | Xác thực: đăng ký, đăng nhập, JWT, phân quyền | FR01–03 | P1 | 1 | 2.1 |
| 2.3 | Trắc nghiệm + gợi ý (services/scoring) | FR04–05 | P1 | 0.75 | 2.2 |
| 2.4 | Lưu phiên + thống kê + chuỗi (services/streak) | FR12–13 | P1 | 1.25 | 2.2 |
| 2.5 | Thời gian biểu: TKB, ghi chú, kỳ thi, bài tập | FR14–17 | P2 | 1.25 | 2.2 |
| 2.6 | Cài đặt + đổi mật khẩu | FR19 | P2 | 0.5 | 2.2 |
| 2.7 | Admin API | FR20 | P2 | 0.5 | 2.2 |
| 2.8 | Mailer + scheduler nhắc bài tập | FR18 | P1 | 1 | 2.5 |
| 3 | **Frontend** | | | | |
| 3.1 | Trang đăng nhập/đăng ký + logo | FR01–02 | P1 | 1 | 2.2 |
| 3.2 | Trang trắc nghiệm | FR05 | P1 | 0.75 | 2.3 |
| 3.3 | Đồng hồ + thông báo + học thêm | FR07–11 | P1 | 2 | 2.4 |
| 3.4 | Thống kê (Chart.js) + chuỗi | FR12–13 | P1 | 1 | 2.4 |
| 3.5 | Thời gian biểu (lưới tuần, ghi chú, thi, bài tập) | FR14–17 | P2 | 1.5 | 2.5 |
| 3.6 | Cài đặt, trang Admin | FR19–20 | P2 | 1 | 2.6, 2.7 |
| 4 | **Kiểm thử và triển khai** | | | | |
| 4.1 | pytest cho API chính + kiểm thử tay theo AC | AC01–12 | P1 | 1 | 2.x, 3.x |
| 4.2 | Triển khai VPS (systemd + Nginx), cấu hình Gmail | AC11 | P1 | 1.5 | 4.1 |
| 5 | **Tiện ích Chrome** | FR21 | P3 | 1.5 | 4.2 |
| 6 | **Bàn giao** | | | | |
| 6.1 | README, TEST-REPORT, RELEASE, tag v1.0 | — | P1 | 1 | 4.x |
| 6.2 | Báo cáo 20–30 trang | — | P1 | 3 | 6.1 |
| 6.3 | Slide + kịch bản demo + diễn tập | — | P1 | 1.5 | 6.2 |
| | **Tổng** | | | **≈ 28** | |

## 3. Lịch

| Khối | Mục tiêu | Đầu ra dự kiến | Mốc tự kiểm tra | Kết quả thực tế và điều chỉnh |
|---|---|---|---|---|
| Ngày 1 – sáng (11/12) | 1.1, 1.2, 2.1, 2.2 | Bộ docs, repo, đăng nhập API chạy | Đăng nhập được qua `/docs` | |
| Ngày 1 – chiều | 2.3, 2.4, 3.1, 3.2, 3.3 | Luồng cốt lõi chạy trên máy | AC01–AC06 đạt | |
| Ngày 1 – tối | 2.5–2.8, 3.4, 3.5 | Thống kê, thời gian biểu, email | AC07, AC08 | |
| Ngày 2 – sáng (12/12) | 3.6, 4.1, 4.2 | Bản chạy công khai trên VPS | AC09–AC11 | |
| Ngày 2 – chiều | 5, 6.1 | Tiện ích Chrome, tag `v1.0` | AC12 | |
| Ngày 2 – tối | 6.2, 6.3 | Báo cáo, slide | Đọc lại theo checklist mục 6 của hướng dẫn | |
| Ngày thi | Nộp và thuyết trình | Repo/tag, báo cáo, slide, link demo | Theo lịch thi | |

**Phương án cắt giảm khi trễ** (theo thứ tự): hình nền tùy chỉnh → tiện ích Chrome chỉ chạy offline (không đồng bộ) → danh hiệu chỉ giữ 2 mức → trang Admin chỉ có danh sách.

## 4. Nhật ký thay đổi so với kế hoạch

| Ngày | Thay đổi | Lý do | Ảnh hưởng |
|---|---|---|---|
| 11/12/2026 | Chọn SQLite thay vì PostgreSQL | Thời gian ngắn, không cần cài máy chủ CSDL | Không ảnh hưởng chức năng |
| 11/12/2026 | Ngày thi là 13:00 ngày 12/12 → dồn lịch: code xong chiều 11/12, deploy VPS tối 11/12 (block 19:00–01:00), sáng 12/12 viết báo cáo + slide | Thời gian còn lại ngắn hơn dự kiến | Tiện ích Chrome chuyển thành hạng mục làm nếu còn thời gian |
| 11/12/2026 | Block VPS chỉ 6 giờ, quota 10 giờ/tuần → demo ngày thi chạy trên laptop; VPS dùng để triển khai và lấy bằng chứng | Ràng buộc hạ tầng vLab | Ghi vào RISKS R5 |
| 11/12/2026 | Đóng gói Chart.js vào `frontend/vendor/` thay vì dùng CDN | Demo không phụ thuộc Internet | Không |
| 11/12/2026 | Phản hồi khi chạy thử: TKB cần đánh dấu nghỉ/online theo tuần, ô giờ/tiết phải có khung và bắt buộc nhập; bài tập sát hạn không được mail | Tự kiểm thử trên máy | Thêm bảng `timetable_overrides`, kiểm tra dữ liệu 2 phía, quét mail mỗi 1 phút + gửi ngay khi tạo bài |
| 11/12/2026 | Bổ sung yêu cầu: OTP xác nhận đăng ký, OTP đổi mật khẩu, quên mật khẩu, mail xác nhận khi thêm bài tập, mail đúng giờ hạn | Phản hồi khi tự dùng thử | Thêm bảng `otp_codes`, cột `email_verified`, `reminded_due` (tự nâng cấp CSDL cũ khi khởi động) |
| 12/12/2026 | Admin chỉ dùng trang Quản trị; thêm biểu đồ hoạt động, top người học, chi tiết người dùng, đặt lại mật khẩu, đổi vai trò, xóa tài khoản, nhật ký email, gửi thông báo | Vai trò admin trước đó còn mỏng, lẫn với chức năng người dùng | Thêm bảng `mail_logs`; 12 ca kiểm thử |
| 12/12/2026 | Không triển khai VPS vLab; triển khai Render + Google Apps Script gửi mail | Block VPS hạn chế; Render miễn phí chặn SMTP | Cập nhật RELEASE.md |
| 11/12/2026 | Danh hiệu không xét số giờ của ngày hôm nay (ngày chưa kết thúc) | Phát hiện khi chạy thử tài khoản demo | Cập nhật DESIGN §6 |

## 5. Quy ước Git

- Nhánh `main` luôn chạy được; làm chức năng trên nhánh `feat/<tên>` nếu kịp, gộp lại sau khi chạy thử.
- Thông điệp commit: `<loại>: <việc đã làm>`, với loại là `feat`, `fix`, `docs`, `test`, `chore`, `style`. Ví dụ: `feat: thêm API đăng nhập JWT`, `docs: cập nhật PLAN sau ngày 1`.
- Commit sau mỗi hạng mục WBS hoàn thành; không commit `.env`, `*.db`, `venv/`.
- Tag phiên bản bàn giao: `v1.0` (bản thuyết trình).
