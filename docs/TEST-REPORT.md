# TEST-REPORT — Kết quả kiểm thử Pomoruby v1.0

> Ngày kiểm thử: 11–12/12/2026 · Môi trường: Windows 11 / Linux, Python 3.12, Chromium/Chrome, SQLite

## 1. Kiểm thử tự động (pytest)

Chạy: `cd backend && pytest -v` → **12 passed**

| Ca kiểm thử | Nội dung | Tiêu chí | Kết quả |
|---|---|---|---|
| test_register_and_duplicate | Đăng ký + OTP; email trùng bị từ chối | AC01 | Đạt |
| test_demo_login | Đăng nhập demo; sai mật khẩu bị từ chối | AC02 | Đạt |
| test_quiz | Thiếu câu → 400; chấm mức 1/3/5 đúng quy tắc đảo điểm | AC03 | Đạt |
| test_session_and_stats | Lưu phiên có học thêm; phiên nghỉ không tính; 4 kiểu thống kê | AC05–06 | Đạt |
| test_cannot_touch_other_users_data | B không sửa/xóa/thấy bài tập của A | AC07 | Đạt |
| test_admin_permissions | User gọi API admin → 403; bị khóa → không đăng nhập, token cũ bị từ chối | AC09–10 | Đạt |
| test_reminders_and_created_mail | Mail khi tạo; nhắc 3 ngày / 24 giờ / bài còn 10 phút; không gửi trùng; hạn quá khứ → 400 | AC08, AC15 | Đạt |
| test_due_mail | Đến hạn → đúng 1 mail “ĐÃ ĐẾN HẠN” | AC18 | Đạt |
| test_otp_flows | Chưa xác nhận → 409; OTP sai; đổi mật khẩu cần OTP; quên mật khẩu | AC16–17 | Đạt |
| test_timetable_validation_and_week_override | Giờ/tiết/phòng sai → 422; đánh dấu nghỉ chỉ áp dụng tuần hiện tại | AC13–14 | Đạt |
| test_admin_features | Tổng quan, hoạt động, top; chi tiết người dùng; đặt lại mật khẩu (mail mật khẩu tạm, mật khẩu cũ hết hiệu lực); đổi vai trò; không tự xóa mình; gửi thông báo; xóa tài khoản | FR20 | Đạt |
| test_streak_rules | 10 ngày → Chiến tướng; > 24 giờ → mất chuỗi; 1 ngày → Tân binh | FR13 | Đạt |

## 2. Kiểm thử giao diện (thủ công + kịch bản Playwright)

| Tiêu chí | Bước | Kết quả |
|---|---|---|
| AC01, AC16 | Đăng ký → OTP sai (báo còn 4 lần) → OTP đúng → trang trắc nghiệm | Đạt |
| AC03 | Trả lời 10 câu → mức 4/5, gợi ý 25/5/15 → Áp dụng | Đạt |
| AC04–06 | Đặt 1 phút → hết giờ: âm báo + thông báo góc phải + đếm “+01:23” → bấm → Nghỉ ngắn; “Hôm nay” ghi 2 phút (+1 học thêm) | Đạt |
| AC13 | Thêm buổi học giờ 10:00–09:00 → báo “Giờ kết thúc phải sau giờ bắt đầu” | Đạt |
| AC14 | Đánh dấu Nghỉ/Online tuần này → “Tiếp ›” → tuần sau bình thường | Đạt |
| AC15 | Thêm bài tập hạn 40 phút → mail “Đã thêm bài tập” + “Sắp hết hạn (còn 39 phút)”; nhãn “24 giờ ✓ đã gửi” | Đạt |
| Quên mật khẩu | OTP → mật khẩu mới → đăng nhập được | Đạt |
| Quản trị | Admin đăng nhập → vào thẳng trang Quản trị; mở app.html bị chuyển về Quản trị; xem chi tiết người dùng; chạy nhắc mail; nhật ký email hiển thị | Đạt |
| Di động | Độ rộng 390px hiển thị đầy đủ | Đạt |
| AC11 | Truy cập qua VPS | Xem RELEASE.md |
| AC12 | Tiện ích Chrome | Chưa thực hiện (cắt khỏi v1.0) |

## 3. Lỗi phát hiện và đã sửa

| # | Lỗi | Cách sửa |
|---|---|---|
| 1 | Tài khoản demo chỉ đạt “Chiến binh” vì giờ học của hôm nay (chưa kết thúc) bị tính | Không xét số giờ của ngày hôm nay khi xếp danh hiệu |
| 2 | Ô giờ học nhập tự do (“9h - 12h”) vẫn được chấp nhận; thiếu trường không báo | Khung giờ `type=time`, tiết là ô số; kiểm tra ở trình duyệt và server (422) |
| 3 | Không đánh dấu được buổi nghỉ/online trong một tuần | Bảng `timetable_overrides` theo tuần |
| 4 | Bài tập còn 10 phút không được mail (chu kỳ quét 10 phút) | Gửi ngay khi tạo (BackgroundTasks), quét mỗi 1 phút |
| 5 | CSDL cũ thiếu cột mới sau khi nâng cấp | Hàm `migrate()` tự thêm cột khi khởi động |

## 4. Ca lỗi dùng khi demo
Thêm buổi học với giờ kết thúc trước giờ bắt đầu → hệ thống báo lỗi, không lưu.
