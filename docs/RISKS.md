# RISKS — Rủi ro và chất lượng

> Cập nhật: 11/12/2026 · Thang: Khả năng (K) và Tác động (T) từ 1–3; Mức = K × T

## 1. Sổ rủi ro

| ID | Rủi ro | K | T | Mức | Dấu hiệu | Ứng phó | Trạng thái |
|---|---|---|---|---|---|---|---|
| R1 | Không đủ thời gian (2 ngày) | 3 | 3 | 9 | Hết khối nửa ngày mà mốc kiểm tra chưa đạt | Làm P1 trước; cắt theo thứ tự ở PLAN §3; dùng AI hỗ trợ sinh code và ghi rõ trong báo cáo | Đang theo dõi |
| R2 | Gmail chặn đăng nhập SMTP | 2 | 2 | 4 | Lỗi `535 Authentication failed` | Bật xác minh 2 bước, tạo App Password; dự phòng: ghi log nội dung mail ra console để demo | Mở |
| R3 | Trình duyệt chặn thông báo hoặc âm thanh tự phát | 2 | 2 | 4 | Không hiện thông báo hệ điều hành | Luôn có hộp thông báo trong trang; xin quyền khi người dùng bấm Bắt đầu lần đầu | Mở |
| R4 | Đồng hồ lệch khi tab chạy nền (trình duyệt hãm `setInterval`) | 2 | 2 | 4 | Hết giờ muộn hơn thực tế | Tính theo mốc `endAt` và `Date.now()`, không đếm số lần tick | Đã xử lý trong thiết kế |
| R5 | Lỗi khi triển khai VPS (cổng, Nginx, quyền tệp); block vLab chỉ 6 giờ nên web tắt khi hết block | 3 | 3 | 9 | Trang trả 502/404; hết block | Chạy thử `uvicorn` trực tiếp trước; xem log; demo ngày thi chạy trên laptop theo README; giữ ảnh chụp bản chạy trên VPS làm bằng chứng | Đang xử lý |
| R6 | Lộ mật khẩu SMTP/khóa JWT lên Git | 1 | 3 | 3 | `.env` xuất hiện trong `git status` | `.gitignore` có `.env`; chỉ commit `.env.example` | Đã xử lý |
| R7 | Lệch múi giờ (server UTC, người dùng UTC+7) làm sai thống kê theo ngày | 2 | 2 | 4 | Phiên lúc 23h hiện sang ngày sau | Quy đổi mọi mốc về Asia/Ho_Chi_Minh khi gom nhóm | Mở |
| R8 | Tiện ích Chrome bị CORS chặn khi gọi API | 2 | 1 | 2 | Lỗi CORS trong console | Khai báo `host_permissions` trong manifest + CORSMiddleware | Mở |
| R9 | Không giải thích được code do AI sinh khi bị hỏi | 2 | 3 | 6 | Không trả lời được câu "chức năng X nằm ở đâu" | Đọc lại từng tệp, chú thích tiếng Việt ở các hàm chính, diễn tập hỏi đáp | Mở |

## 2. Tiêu chí chất lượng

| Đặc tính (ISO 25010) | Tiêu chí đo | Cách kiểm |
|---|---|---|
| Phù hợp chức năng | 12/12 tiêu chí chấp nhận AC01–AC12 đạt | Kiểm thử tay theo TEST-REPORT |
| Bảo mật | Không truy cập chéo dữ liệu; API admin chặn user | pytest `test_permissions` |
| Tin cậy | Phiên tập trung không bị mất khi đóng tab | Thử AC06 + đóng tab khi đang học thêm |
| Khả dụng | Toàn bộ chữ tiếng Việt; dùng được trên điện thoại | Mở DevTools ở 375px |
| Hiệu năng | API < 500 ms | Xem thời gian ở tab Network |

Ca thử chi tiết và kết quả ghi ở `docs/TEST-REPORT.md` (tạo ở Bước kiểm thử).
