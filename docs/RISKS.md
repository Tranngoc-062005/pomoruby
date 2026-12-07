# Sổ rủi ro — Focus Pomodoro

> Lập ngày 07/12/2026. Xác suất (X) và tác động (T) theo thang 1–3; mức = X × T.

| Mã | Rủi ro | X | T | Mức | Dấu hiệu sớm | Chiến lược | Biện pháp ứng phó | Trạng thái |
|---|---|---|---|---|---|---|---|---|
| R1 | Không kịp hoàn thành trong 4 ngày | 3 | 3 | 9 | Cuối ngày chưa đạt mốc trong `PLAN.md` | Giảm thiểu | Cắt theo MoSCoW: bỏ Could trước, rồi Should; luồng chính luôn ưu tiên | Đang theo dõi |
| R2 | Không đặt được block VPS hoặc block hết hạn khi đang làm | 2 | 3 | 6 | Portal hết block trống; SSH báo Permission denied | Giảm thiểu | Đặt block sớm; mã luôn trên GitHub; backend chạy bằng systemd nên vẫn sống khi hết block; dự phòng demo trên máy cá nhân | Đang theo dõi |
| R3 | Lộ khóa bí mật / mật khẩu email lên repo công khai | 2 | 3 | 6 | `git status` có file `.env` | Tránh | `.gitignore` chặn `.env`; chỉ commit `.env.example`; kiểm tra trước mỗi commit; nếu lộ thì đổi khóa ngay | Đang theo dõi |
| R4 | Gmail chặn gửi SMTP hoặc chưa có mật khẩu ứng dụng | 2 | 2 | 4 | Lỗi xác thực SMTP khi thử | Giảm thiểu | Dùng App Password; chế độ dự phòng ghi email ra log để vẫn chứng minh được logic | Đang theo dõi |
| R5 | Thư viện chưa hỗ trợ Python 3.15 trên máy cá nhân | 2 | 2 | 4 | Lỗi khi cài gói | Tránh | Cố định Python 3.12 bằng `uv` cho cả máy cá nhân và VPS | Đã xử lý (07/12) |
| R6 | Giao diện cũ khó nối với API | 2 | 2 | 4 | Phải sửa nhiều chỗ để lấy/ghi dữ liệu | Giảm thiểu | Tách module gọi API riêng; nối từng màn hình theo thứ tự luồng chính | Đang theo dõi |
| R7 | Lệch múi giờ (VPS dùng UTC) làm sai thống kê theo ngày và giờ gửi email | 2 | 2 | 4 | Phiên học tối bị tính sang ngày khác | Giảm thiểu | Lưu UTC, quy đổi sang UTC+7 khi tính theo ngày; có ca kiểm thử riêng | Đang theo dõi |
| R8 | Mất dữ liệu SQLite trên VPS khi triển khai lại | 1 | 3 | 3 | File `focus.db` bị ghi đè/xóa | Giảm thiểu | File CSDL nằm ngoài Git; sao lưu trước mỗi lần deploy | Đang theo dõi |
| R9 | Dịch vụ trên VPS chết (lỗi 502) mà không biết | 2 | 3 | 6 | Trang trả 502 | Giảm thiểu | systemd `Restart=always`; kiểm tra `/api/health` sau mỗi deploy | Đang theo dõi |

## Nhật ký rủi ro phát sinh

| Ngày | Rủi ro | Chuyện gì xảy ra | Đã xử lý thế nào |
|---|---|---|---|
| 07/12 | R5 | Máy cá nhân dùng Python 3.15 | Dùng `uv` cố định Python 3.12 |
